import json
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

_JARVIS_ROOT = str(Path(__file__).resolve().parent.parent)
if _JARVIS_ROOT not in sys.path:
    sys.path.insert(0, _JARVIS_ROOT)

import modules.mini_jarvis_cloud as mc


DEFAULT_DB_PATH = Path.home() / "JARVIS" / "data" / "main_jarvis_cloud.db"


class MainJarvisCloudDB:
    """SQLite-backed DB account and auto-expanding 300 TB cloud storage for Main JARVIS."""

    def __init__(
        self,
        db_path: Path = DEFAULT_DB_PATH,
        bridge: mc.MiniJarvisCloudBridge = mc.BRIDGE,
        default_quota_tb: int = 300,
    ) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.bridge = bridge
        self.default_quota_tb = default_quota_tb
        self.auto_expand_enabled = True
        self._init_db()
        self.ensure_default_account(quota_tb=self.default_quota_tb)

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS cloud_accounts (
                    account_id TEXT PRIMARY KEY,
                    owner_auth_mode TEXT NOT NULL,
                    mini_owner TEXT NOT NULL,
                    mini_total_brain INTEGER NOT NULL,
                    mini_brain_share INTEGER NOT NULL,
                    routed_to_main_brain INTEGER NOT NULL,
                    storage_quota_mb INTEGER NOT NULL,
                    used_storage_mb INTEGER NOT NULL DEFAULT 0,
                    auto_expand INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            cols = {
                row["name"]
                for row in conn.execute("PRAGMA table_info(cloud_accounts)").fetchall()
            }
            if "used_storage_mb" not in cols:
                conn.execute("ALTER TABLE cloud_accounts ADD COLUMN used_storage_mb INTEGER NOT NULL DEFAULT 0")
            if "auto_expand" not in cols:
                conn.execute("ALTER TABLE cloud_accounts ADD COLUMN auto_expand INTEGER NOT NULL DEFAULT 1")

            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS cloud_storage_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    account_id TEXT NOT NULL,
                    storage_key TEXT NOT NULL,
                    category TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    size_mb INTEGER NOT NULL DEFAULT 1,
                    mini_brain_percent INTEGER NOT NULL,
                    main_brain_percent INTEGER NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (account_id) REFERENCES cloud_accounts(account_id)
                )
                """
            )
            item_cols = {
                row["name"]
                for row in conn.execute("PRAGMA table_info(cloud_storage_items)").fetchall()
            }
            if "size_mb" not in item_cols:
                conn.execute("ALTER TABLE cloud_storage_items ADD COLUMN size_mb INTEGER NOT NULL DEFAULT 1")

    def ensure_default_account(
        self,
        account_id: str = "MAIN_JARVIS_CLOUD_DB_01",
        quota_tb: Optional[int] = None,
    ) -> Dict[str, Any]:
        target_tb = quota_tb if quota_tb is not None else self.default_quota_tb
        now = datetime.now(timezone.utc).isoformat()
        quota_mb = target_tb * 1024 * 1024
        mini_total = getattr(self.bridge, "mini_total_brain", 100)
        mini_share = getattr(self.bridge, "mini_brain_capacity", 20)
        to_main = getattr(self.bridge, "mini_to_main_brain_share", 80)

        with self._connect() as conn:
            existing = conn.execute(
                "SELECT * FROM cloud_accounts WHERE account_id = ?", (account_id,)
            ).fetchone()
            if existing is None:
                conn.execute(
                    """
                    INSERT INTO cloud_accounts (
                        account_id, owner_auth_mode, mini_owner,
                        mini_total_brain, mini_brain_share, routed_to_main_brain,
                        storage_quota_mb, used_storage_mb, auto_expand, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?)
                    """,
                    (
                        account_id,
                        self.bridge.owner_auth_mode,
                        self.bridge.mini_owner,
                        mini_total,
                        mini_share,
                        to_main,
                        quota_mb,
                        1 if self.auto_expand_enabled else 0,
                        now,
                        now,
                    ),
                )
            else:
                conn.execute(
                    """
                    UPDATE cloud_accounts
                    SET owner_auth_mode = ?, mini_owner = ?,
                        mini_total_brain = ?, mini_brain_share = ?, routed_to_main_brain = ?,
                        storage_quota_mb = ?, auto_expand = ?, updated_at = ?
                    WHERE account_id = ?
                    """,
                    (
                        self.bridge.owner_auth_mode,
                        self.bridge.mini_owner,
                        mini_total,
                        mini_share,
                        to_main,
                        quota_mb,
                        1 if self.auto_expand_enabled else 0,
                        now,
                        account_id,
                    ),
                )
        return self.get_account(account_id)

    def get_account(self, account_id: str = "MAIN_JARVIS_CLOUD_DB_01") -> Optional[Dict[str, Any]]:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM cloud_accounts WHERE account_id = ?", (account_id,)
            ).fetchone()
            return dict(row) if row else None

    def list_accounts(self) -> List[Dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM cloud_accounts ORDER BY account_id ASC"
            ).fetchall()
            return [dict(r) for r in rows]

    def auto_create_cloud_storage(self, needed_mb: int = 0) -> Dict[str, Any]:
        """Automatically creates a new 300 TB cloud DB account when current storage is insufficient."""
        accounts = self.list_accounts()
        next_index = len(accounts) + 1
        new_account_id = f"MAIN_JARVIS_CLOUD_DB_{next_index:02d}"
        add_tb = self.default_quota_tb
        if needed_mb > 0:
            required_tb = (needed_mb // (1024 * 1024)) + 1
            if required_tb > add_tb:
                add_tb = required_tb
        created = self.ensure_default_account(account_id=new_account_id, quota_tb=add_tb)
        return {
            "auto_created": True,
            "new_account_id": new_account_id,
            "added_quota_tb": add_tb,
            "account": created,
        }

    def ensure_storage_capacity(
        self,
        required_mb: int,
        account_id: str = "MAIN_JARVIS_CLOUD_DB_01",
    ) -> Dict[str, Any]:
        """Checks available space; if insufficient, auto-creates a new storage cloud."""
        acc = self.ensure_default_account(account_id=account_id)
        quota_mb = acc["storage_quota_mb"]
        used_mb = acc.get("used_storage_mb", 0)
        free_mb = quota_mb - used_mb

        if free_mb >= required_mb:
            return {
                "active_account_id": account_id,
                "auto_expanded": False,
                "free_mb": free_mb,
            }

        deficit_mb = required_mb - max(free_mb, 0)
        created = self.auto_create_cloud_storage(needed_mb=deficit_mb)
        return {
            "active_account_id": created["new_account_id"],
            "auto_expanded": True,
            "created_cloud": created,
        }

    def store_item(
        self,
        storage_key: str,
        payload: Any,
        category: str = "general",
        size_mb: int = 1,
        account_id: str = "MAIN_JARVIS_CLOUD_DB_01",
    ) -> Dict[str, Any]:
        cap = self.ensure_storage_capacity(required_mb=max(size_mb, 1), account_id=account_id)
        target_account = cap["active_account_id"]

        now = datetime.now(timezone.utc).isoformat()
        mini_share = getattr(self.bridge, "mini_brain_capacity", 20)
        to_main = getattr(self.bridge, "mini_to_main_brain_share", 80)
        serialized = json.dumps(payload, ensure_ascii=False)

        with self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO cloud_storage_items (
                    account_id, storage_key, category, payload_json, size_mb,
                    mini_brain_percent, main_brain_percent, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (target_account, storage_key, category, serialized, size_mb, mini_share, to_main, now),
            )
            conn.execute(
                """
                UPDATE cloud_accounts
                SET used_storage_mb = used_storage_mb + ?, updated_at = ?
                WHERE account_id = ?
                """,
                (size_mb, now, target_account),
            )
            item_id = cur.lastrowid

        return {
            "id": item_id,
            "account_id": target_account,
            "auto_expanded": cap["auto_expanded"],
            "storage_key": storage_key,
            "category": category,
            "size_mb": size_mb,
            "mini_brain_percent": mini_share,
            "main_brain_percent": to_main,
            "created_at": now,
        }

    def summary(self, account_id: str = "MAIN_JARVIS_CLOUD_DB_01") -> Dict[str, Any]:
        accounts = self.list_accounts()
        if not accounts:
            acc = self.ensure_default_account(account_id=account_id)
            accounts = [acc] if acc else []

        total_quota_mb = sum(a.get("storage_quota_mb", 0) for a in accounts)
        total_used_mb = sum(a.get("used_storage_mb", 0) for a in accounts)
        primary_acc = accounts[0] if accounts else None

        with self._connect() as conn:
            count_row = conn.execute(
                "SELECT COUNT(*) AS total_items FROM cloud_storage_items"
            ).fetchone()

        return {
            "db_path": str(self.db_path),
            "cloud_accounts_count": len(accounts),
            "accounts": accounts,
            "quota_tb": round(total_quota_mb / 1024 / 1024, 2),
            "quota_gb": round(total_quota_mb / 1024, 2),
            "quota_mb": total_quota_mb,
            "used_mb": total_used_mb,
            "auto_expand": self.auto_expand_enabled,
            "account": primary_acc,
            "stored_items_count": count_row["total_items"] if count_row else 0,
        }


CLOUD_DB = MainJarvisCloudDB()


if __name__ == "__main__":
    print(json.dumps(CLOUD_DB.summary(), ensure_ascii=False, indent=2))

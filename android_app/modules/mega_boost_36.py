import importlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

_JARVIS_ROOT = str(Path(__file__).resolve().parent.parent)
if _JARVIS_ROOT not in sys.path:
    sys.path.insert(0, _JARVIS_ROOT)

import modules.mini_jarvis_cloud as mc
from modules.main_cloud_db import CLOUD_DB


class MegaBoost36Engine:
    """Slot 36 assistant layer: boost, mega boost, mega knowledge, and auto-repair for slot 35 & system."""

    def __init__(self) -> None:
        self.slot_number = 36
        self.role = "assistant_layer_for_35_and_system"
        self.boost_mode = "MEGA_BOOST_ULTRA_LEGEND"
        self.auto_repair_enabled = True
        self.auto_boost_enabled = True
        self.response_speed_profile = "ULTRA_FAST_UNDERSTANDING"

    def _repair_core_modules(self) -> List[Dict[str, Any]]:
        """Checks and auto-repairs/reloads core modules including slot 35 (main_jarvis_cloud)."""
        targets = [
            "modules.mini_jarvis_cloud",
            "modules.main_cloud_db",
            "main_jarvis_cloud",
        ]
        repairs: List[Dict[str, Any]] = []

        for mod_name in targets:
            try:
                if mod_name in sys.modules:
                    importlib.reload(sys.modules[mod_name])
                else:
                    importlib.import_module(mod_name)
                repairs.append({"module": mod_name, "status": "healthy_or_repaired"})
            except Exception as exc:
                repairs.append({"module": mod_name, "status": "repair_needed", "error": str(exc)})

        # Ensure 300 TB DB account and auto-expand are intact
        try:
            CLOUD_DB.auto_expand_enabled = True
            CLOUD_DB.ensure_default_account(quota_tb=300)
            repairs.append({"module": "cloud_db_300tb_quota", "status": "verified"})
        except Exception as exc:
            repairs.append({"module": "cloud_db_300tb_quota", "status": "error", "error": str(exc)})

        return repairs

    def run_slot_36(self, user_prompt: str = "35 + boost + auto repair + mega boost + mega knowledge") -> Dict[str, Any]:
        """Executes auto-repair, mega boost, and syncs telemetry into Main JARVIS 300 TB cloud DB."""
        now = datetime.now(timezone.utc).isoformat()
        repair_log = self._repair_core_modules() if self.auto_repair_enabled else []
        db_summary = CLOUD_DB.summary()

        boost_state = {
            "slot": self.slot_number,
            "is_main_task": False,
            "role": self.role,
            "boost_mode": self.boost_mode,
            "mega_knowledge": True,
            "ultra_brain_legend": True,
            "auto_boost": self.auto_boost_enabled,
            "auto_repair": self.auto_repair_enabled,
            "fast_comprehension_and_response": True,
            "mini_total_brain": 100,
            "mini_brain_percent": mc.BRIDGE.mini_brain_capacity,
            "to_main_brain_percent": mc.BRIDGE.mini_to_main_brain_share,
            "mini_owner": mc.BRIDGE.mini_owner,
            "owner_auth_mode": mc.BRIDGE.owner_auth_mode,
            "storage_quota_tb": db_summary.get("quota_tb", 300.0),
            "cloud_accounts_count": db_summary.get("cloud_accounts_count", 1),
            "repairs": repair_log,
            "last_command": user_prompt,
            "timestamp": now,
        }

        CLOUD_DB.store_item(
            storage_key="slot_36_mega_boost_status",
            payload=boost_state,
            category="slot_36_boost_repair",
            size_mb=1,
        )

        print("=== SLOT 36: MEGA BOOST & AUTO REPAIR ACTIVE ===")
        print("Role: Assistant layer supporting Slot 35 & full JARVIS system (Not a standalone main task)")
        print(
            f"Mode: {self.boost_mode} | Auto-Boost: ON | Auto-Repair: ON | "
            f"Storage: {db_summary.get('quota_tb', 300.0)} TB"
        )
        for item in repair_log:
            print(f" - Check/Repair [{item['module']}]: {item['status']}")

        return boost_state


MEGA_BOOST_36 = MegaBoost36Engine()


if __name__ == "__main__":
    print(json.dumps(MEGA_BOOST_36.run_slot_36(), ensure_ascii=False, indent=2))

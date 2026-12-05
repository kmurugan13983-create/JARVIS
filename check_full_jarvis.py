import importlib
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

_JARVIS_ROOT = str(Path(__file__).resolve().parent)
if _JARVIS_ROOT not in sys.path:
    sys.path.insert(0, _JARVIS_ROOT)


def check_jarvis_all_systems() -> Dict[str, Any]:
    """Checks all core JARVIS modules, 300 TB Cloud DB + auto-expand, Slot 36, and Auto Commander."""
    modules_to_check = [
        "modules.mini_jarvis_cloud",
        "modules.main_cloud_db",
        "modules.mega_boost_36",
        "modules.dual_jarvis_flow",
        "modules.main_auto_commander",
    ]

    module_results: List[Dict[str, str]] = []
    all_ok = True

    for mod_name in modules_to_check:
        try:
            importlib.import_module(mod_name)
            module_results.append({"module": mod_name, "status": "OK"})
            print(f"[OK] {mod_name}")
        except Exception as exc:
            all_ok = False
            module_results.append({"module": mod_name, "status": f"ERROR: {exc}"})
            print(f"[FAIL] {mod_name} -> {exc}")

    db_info: Dict[str, Any] = {}
    try:
        from modules.main_cloud_db import CLOUD_DB

        db_info = CLOUD_DB.summary()
        print(
            f"[OK] Cloud DB: {db_info.get('quota_tb')} TB | "
            f"Accounts: {db_info.get('cloud_accounts_count')} | "
            f"Auto-Expand: {db_info.get('auto_expand')} | "
            f"Stored Items: {db_info.get('stored_items_count')}"
        )
    except Exception as exc:
        all_ok = False
        print(f"[FAIL] Cloud DB check -> {exc}")

    try:
        from modules.mega_boost_36 import MEGA_BOOST_36

        slot36 = MEGA_BOOST_36.run_slot_36("full_system_health_check")
        print(f"[OK] Slot 36 Mode: {slot36.get('boost_mode')}")
    except Exception as exc:
        all_ok = False
        print(f"[FAIL] Slot 36 check -> {exc}")

    final_status = "FULL_JARVIS_RUNNING_OK" if all_ok else "PARTIAL_OR_ISSUE_DETECTED"
    print(f"\nமுடிவு: {final_status}")

    return {
        "overall_status": final_status,
        "all_running": all_ok,
        "modules": module_results,
        "cloud_summary": {
            "quota_tb": db_info.get("quota_tb"),
            "cloud_accounts_count": db_info.get("cloud_accounts_count"),
            "auto_expand": db_info.get("auto_expand"),
            "stored_items_count": db_info.get("stored_items_count"),
        },
    }


if __name__ == "__main__":
    summary = check_jarvis_all_systems()
    print(json.dumps(summary, ensure_ascii=False, indent=2))

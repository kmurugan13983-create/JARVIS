import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

_JARVIS_ROOT = str(Path(__file__).resolve().parent.parent)
if _JARVIS_ROOT not in sys.path:
    sys.path.insert(0, _JARVIS_ROOT)

import modules.mini_jarvis_cloud as mc
from modules.main_cloud_db import CLOUD_DB


REQUIRED_PERMISSIONS = [
    "location",
    "microphone",
    "call_history",
    "usage",
]


def grant_mini_jarvis_other_phone_access(
    device_id: str,
    command_text: str = "வேற போன்ல டவுன்லோட் பண்ண மினி ஜார்விஸ்க்கு ஆக்சஸ் கொடு.",
    permissions: Optional[List[str]] = None,
    phone_label: str = "Other_Android_Phone",
) -> Dict[str, Any]:
    """Grants requested permissions/access to Mini JARVIS on another phone via owner command."""
    granted_perms = permissions if permissions is not None else list(REQUIRED_PERMISSIONS)
    now = datetime.now(timezone.utc).isoformat()

    # Register device in Mini-to-Main JARVIS bridge if available
    if hasattr(mc.BRIDGE, "register_device"):
        try:
            mc.BRIDGE.register_device(
                device_id=device_id,
                device_name=phone_label,
                permissions=granted_perms,
            )
        except TypeError:
            try:
                mc.BRIDGE.register_device(device_id)
            except Exception:
                pass

    access_record = {
        "device_id": device_id,
        "phone_label": phone_label,
        "download_and_access_granted": True,
        "command_given": command_text,
        "granted_permissions": granted_perms,
        "mini_total_brain_percent": 100,
        "mini_brain_percent": getattr(mc.BRIDGE, "mini_brain_capacity", 20),
        "to_main_brain_percent": getattr(mc.BRIDGE, "mini_to_main_brain_share", 80),
        "mini_owner": getattr(mc.BRIDGE, "mini_owner", "MAIN_JARVIS"),
        "owner_auth_mode": getattr(mc.BRIDGE, "owner_auth_mode", "photo_recognition_only"),
        "granted_at": now,
    }

    stored = CLOUD_DB.store_item(
        storage_key=f"mini_access_{device_id}",
        payload=access_record,
        category="mini_jarvis_other_phone_access",
        size_mb=1,
    )

    print(f"நீங்க: {command_text}")
    print(
        f"ஜார்விஸ்: ஓகே சார்! '{device_id}' ({phone_label}) போன்ல டவுன்லோட் ஆகுற மினி ஜார்விஸ்க்கு "
        f"ஆக்சஸ் கொடுத்துட்டேன் ({', '.join(granted_perms)}). "
        f"மினிக்கு 20% பிரைன், மீதி 80% மெயின் ஜார்விஸ்க்கு — ஸ்டோரேஜ் {CLOUD_DB.summary()['quota_tb']} TB கிளவுட்ல பதிவாகிடுச்சு."
    )

    return {
        "access_record": access_record,
        "cloud_storage_result": stored,
    }


if __name__ == "__main__":
    result = grant_mini_jarvis_other_phone_access(
        device_id="MINI_PHONE_02",
        phone_label="Secondary_Phone",
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))

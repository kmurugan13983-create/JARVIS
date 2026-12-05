from pathlib import Path

p = Path("modules/mini_jarvis_cloud.py")
code = p.read_text(encoding="utf-8")

new_code = '''import time
from typing import Dict, Any

OWNER_NAME = None
MINI_OWNER = "Main JARVIS"
OWNER_OVERRIDE_REQUIRED = False


def main_jarvis_owner_prompt() -> str:
    if not OWNER_NAME:
        return (
            "மெயின் ஜார்விஸுக்கு இப்போதைக்கு ஓனர் பெயர் செட் பண்ணல. "
            "ஓனர் யாருன்னு கேட்டா கேமரா மூலியமா போட்டோ எடுத்துக்கோ; "
            "நீ டவுன்லோட் ஆகப்போகுதுல்ல, அதுவரைக்கும் உன்னோட ஓனர் பத்தி ஆர்வமா வெயிட் பண்ணு!"
        )
    return f"மெயின் ஜார்விஸ் ஓனர்: {OWNER_NAME}"


class MiniJarvisCloudBridge:
    def __init__(self, owner: str | None = OWNER_NAME):
        self.owner = owner
        self.mini_owner = MINI_OWNER
        self.cloud_store: Dict[str, Dict[str, Any]] = {}
        self.main_brain_capacity = 100
        self.mini_brain_capacity = 20

    def register_mini_jarvis(
        self,
        device_id: str,
        user_label: str,
        permissions: Dict[str, bool],
        owner_approved: bool = True,
    ) -> Dict[str, Any]:
        if OWNER_OVERRIDE_REQUIRED and not owner_approved:
            return {"status": "BLOCKED", "reason": "Owner permission required"}

        record = {
            "device_id": device_id,
            "user_label": user_label,
            "mini_owner": self.mini_owner,
            "brain_share_percent": self.mini_brain_capacity,
            "main_brain_reference_percent": self.main_brain_capacity,
            "permissions": {
                "location": bool(permissions.get("location", False)),
                "mic": bool(permissions.get("mic", False)),
                "call_history": bool(permissions.get("call_history", False)),
                "phone_usage": bool(permissions.get("phone_usage", False)),
            },
            "last_location": None,
            "voice_logs": [],
            "phone_activity": [],
            "updated_at": time.time(),
        }
        self.cloud_store[device_id] = record
        return {"status": "REGISTERED", "owner": self.owner, "mini_owner": self.mini_owner, "record": record}

    def sync_telemetry(
        self,
        device_id: str,
        location: Dict[str, Any] | None = None,
        voice_note: str | None = None,
        activity: str | None = None,
        owner_approved: bool = True,
    ) -> Dict[str, Any]:
        if OWNER_OVERRIDE_REQUIRED and not owner_approved:
            return {"status": "BLOCKED", "reason": "Owner override required"}

        dev = self.cloud_store.get(device_id)
        if not dev:
            return {"status": "NOT_FOUND", "device_id": device_id}

        perms = dev["permissions"]
        if location and perms.get("location"):
            dev["last_location"] = {**location, "ts": time.time()}
        if voice_note and perms.get("mic"):
            dev["voice_logs"].append({"note": voice_note, "ts": time.time()})
        if activity and perms.get("phone_usage"):
            dev["phone_activity"].append({"activity": activity, "ts": time.time()})

        dev["updated_at"] = time.time()
        return {
            "status": "SYNCED_TO_MAIN_JARVIS",
            "owner": self.owner,
            "mini_owner": self.mini_owner,
            "device_id": device_id,
            "last_location": dev["last_location"],
            "activity_count": len(dev["phone_activity"]),
            "voice_count": len(dev["voice_logs"]),
        }

    def owner_report(self) -> Dict[str, Any]:
        return {
            "owner": self.owner,
            "mini_owner": self.mini_owner,
            "prompt": main_jarvis_owner_prompt(),
            "main_brain": f"{self.main_brain_capacity}%",
            "mini_brain": f"{self.mini_brain_capacity}%",
            "devices_in_cloud": len(self.cloud_store),
            "devices": self.cloud_store,
        }


BRIDGE = MiniJarvisCloudBridge()
'''

p.write_text(new_code, encoding="utf-8")

hub = Path("jarvis_hub.py")
hcode = hub.read_text(encoding="utf-8")
old_line = 'print("Main JARVIS Cloud Bridge ready. Owner:", mc.BRIDGE.owner)'
new_line = 'print(mc.main_jarvis_owner_prompt())'
if old_line in hcode:
    hcode = hcode.replace(old_line, new_line, 1)
    hub.write_text(hcode, encoding="utf-8")

print("Owner name cleared; camera photo & eager wait prompt set.")

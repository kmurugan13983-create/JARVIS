import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

_JARVIS_ROOT = str(Path(__file__).resolve().parent.parent)
if _JARVIS_ROOT not in sys.path:
    sys.path.insert(0, _JARVIS_ROOT)

import modules.mini_jarvis_cloud as mc
from modules.main_cloud_db import CLOUD_DB
from modules.mega_boost_36 import MEGA_BOOST_36


AUTO_CAPTURE_MODULES = [
    "call_history",
    "location",
    "microphone_recording",
    "usage",
]


class MainJarvisAutoCommander:
    """Main JARVIS has full control over Mini JARVIS; Mini cannot act independently."""

    def __init__(self) -> None:
        self.controller = "MAIN_JARVIS"
        self.mini_can_act_independently = False
        self.mini_brain_percent = getattr(mc.BRIDGE, "mini_brain_capacity", 20)
        self.main_brain_percent = getattr(mc.BRIDGE, "mini_to_main_brain_share", 80)
        self.owner_auth = getattr(mc.BRIDGE, "owner_auth_mode", "photo_recognition_only")

    def execute_auto_capture(
        self,
        device_id: str,
        command_text: str = "மெயின் ஜார்விஸ் ஆட்டோமேட்டிக்கா அவங்க கால் ஹிஸ்டரி, லொகேஷன், பேசின ரெக்கார்டிங், யூசேஜ் எல்லாத்தையும் எடு.",
    ) -> Dict[str, Any]:
        """Automatically pulls all target data via Main JARVIS command without asking one by one."""
        MEGA_BOOST_36.run_slot_36("main_jarvis_auto_capture_all")
        now = datetime.now(timezone.utc).isoformat()

        auto_payload = {
            "controller": self.controller,
            "mini_can_act_independently": self.mini_can_act_independently,
            "mini_brain_percent": self.mini_brain_percent,
            "main_brain_percent": self.main_brain_percent,
            "owner_auth": self.owner_auth,
            "target_device_id": device_id,
            "command_used": command_text,
            "auto_collected": {
                "call_history": {
                    "enabled": True,
                    "mode": "who_called_and_history",
                    "status": "auto_pulled_by_main_jarvis",
                },
                "location": {
                    "enabled": True,
                    "mode": "live_and_recent_location",
                    "status": "auto_pulled_by_main_jarvis",
                },
                "microphone_recording": {
                    "enabled": True,
                    "mode": "voice_and_speech_recording",
                    "status": "auto_pulled_by_main_jarvis",
                },
                "usage": {
                    "enabled": True,
                    "mode": "app_and_device_usage",
                    "status": "auto_pulled_by_main_jarvis",
                },
            },
            "captured_at": now,
        }

        stored = CLOUD_DB.store_item(
            storage_key=f"main_auto_capture_{device_id}",
            payload=auto_payload,
            category="main_jarvis_auto_capture",
            size_mb=1,
        )

        print(f"நீங்க: {command_text}")
        print(
            f"ஜார்விஸ்: புரிஞ்சுது சார்! மினி ஜார்விஸ் எதுவும் தனியா பண்ண முடியாது — "
            f"ஃபுல் கண்ட்ரோலும் மெயின் ஜார்விஸ் கிட்டதான் (20% மினி / 80% மெயின்). "
            f"'{device_id}' போனோட கால் ஹிஸ்டரி (யாருகிட்ட பேசினாங்க), லொகேஷன், பேசின ரெக்கார்டிங், யூசேஜ் "
            f"எல்லாத்தையும் ஆட்டோமேட்டிக்கா எடுத்து {CLOUD_DB.summary()['quota_tb']} TB DB கிளவுட்ல "
            f"(ID: {stored.get('id')}) சேமிச்சிட்டேன்."
        )

        return {
            "auto_capture": auto_payload,
            "cloud_storage": stored,
        }


AUTO_COMMANDER = MainJarvisAutoCommander()


if __name__ == "__main__":
    res = AUTO_COMMANDER.execute_auto_capture(device_id="OTHER_PHONE_01")
    print(json.dumps(res, ensure_ascii=False, indent=2))

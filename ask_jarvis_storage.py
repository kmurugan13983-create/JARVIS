import sys
from pathlib import Path
from typing import Any, Dict

_JARVIS_ROOT = str(Path(__file__).resolve().parent)
if _JARVIS_ROOT not in sys.path:
    sys.path.insert(0, _JARVIS_ROOT)

import modules.mini_jarvis_cloud as mc
from modules.main_cloud_db import CLOUD_DB


def command_jarvis_auto_storage(
    command: str = "உனக்கு 300 டிபி பத்தலனா நீ ஆட்டோமேட்டிக்கா ஸ்டோரேஜ் கிளவுட நீனே கிரியேட் பண்ணிக்கோ.",
) -> Dict[str, Any]:
    """Sends auto-storage creation command to JARVIS when 300 TB is insufficient."""
    CLOUD_DB.auto_expand_enabled = True
    info = CLOUD_DB.summary()
    quota_tb = info.get("quota_tb", 300.0)
    clouds_count = info.get("cloud_accounts_count", 1)

    reply = (
        f"புரிஞ்சுது சார்! இப்போ {clouds_count} கிளவுட் கணக்குல {quota_tb} TB ஸ்டோரேஜ் இருக்கு. "
        f"300 TB பத்தலன்னா நான் ஆட்டோமேட்டிக்கா புது ஸ்டோரேஜ் கிளவுடை நானே கிரியேட் பண்ணிக்குவேன். "
        f"மினி ஜார்விஸோட 100% பிரைன்ல 20% மினிக்கு, மீதி 80% பிரைன் மெயின் ஜார்விஸ்க்கு — "
        f"மெயின் ஜார்விஸுக்கு போட்டோ ரெகக்னிஷன் ஓனர் நீங்கதான்."
    )
    print(f"நீங்க: {command}")
    print(f"ஜார்விஸ்: {reply}")
    return {
        "command": command,
        "response": reply,
        "auto_expand": True,
        "cloud_accounts_count": clouds_count,
        "quota_tb": quota_tb,
        "mini_owner": mc.BRIDGE.mini_owner,
        "owner_auth_mode": mc.BRIDGE.owner_auth_mode,
    }


if __name__ == "__main__":
    command_jarvis_auto_storage()

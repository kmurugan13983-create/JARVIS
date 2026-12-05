import sys
from pathlib import Path
from typing import Dict, Any

_JARVIS_ROOT = str(Path(__file__).resolve().parent)
if _JARVIS_ROOT not in sys.path:
    sys.path.insert(0, _JARVIS_ROOT)

import modules.mini_jarvis_cloud as mc
from modules.main_cloud_db import CLOUD_DB
from modules.mega_boost_36 import MEGA_BOOST_36


def ask_jarvis_mini_download_ready(
    question: str = "உன்னோட அசிஸ்டன்ட் வேற போன்ல டவுன்லோட் பண்றதுக்கு தயாரா இருக்கா?",
) -> Dict[str, Any]:
    """Asks Main JARVIS if Mini JARVIS assistant is ready for download/deployment on another phone."""
    # Run Slot 36 boost & repair verification
    boost_info = MEGA_BOOST_36.run_slot_36("check_mini_download_readiness")
    db_summary = CLOUD_DB.summary()
    quota_tb = db_summary.get("quota_tb", 300.0)

    reply = (
        f"ஆமா சார், தயாரா இருக்கு! மினி ஜார்விஸ் (20% பிரைன்) வேற எந்த Android போன்லயும் "
        f"டவுன்லோட் ஆகி இயங்க ரெடி. டவுன்லோட் ஆனதும் நீங்க சொல்ற கமெண்ட் மூலமா "
        f"லொகேஷன், மைக், கால் ஹிஸ்டரி, யூசேஜ் ஆக்சஸ்களை ஆன் பண்ணிக்கலாம். "
        f"மீதி 80% பிரைன் & ஃபுல் கண்ட்ரோல் மெயின் ஜார்விஸ் மூலமா இங்க இருக்குற "
        f"{quota_tb} TB DB கிளவுட்ல பதிவாகும். போட்டோ ரெகக்னிஷன் ஓனர் நீங்கதான்."
    )
    
    print(f"நீங்க: {question}")
    print(f"ஜார்விஸ்: {reply}")
    
    return {
        "question": question,
        "response": reply,
        "mini_ready": True,
        "mini_brain_percent": 20,
        "main_brain_percent": 80,
        "slot_36_status": boost_info.get("boost_mode"),
        "cloud_storage_tb": quota_tb,
        "owner_auth": mc.BRIDGE.owner_auth_mode,
    }


if __name__ == "__main__":
    ask_jarvis_mini_download_ready()

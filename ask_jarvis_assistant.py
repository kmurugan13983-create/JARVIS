from typing import Dict, Any
import modules.mini_jarvis_cloud as mc


def ask_jarvis_about_assistant(question: str = "உனக்கு அசிஸ்டன்ட் கொடுத்தது ஓகேவா?") -> Dict[str, Any]:
    """Asks JARVIS whether assigning a Mini JARVIS assistant is okay based on current architecture."""
    reply = (
        "ஆமா, ஓகேதான்! மினி ஜார்விஸுக்கு 100% பிரைன் — அதுல 20% மினி ஜார்விஸ்க்குப் போகும்; "
        "100-ல 20 போக மீதி இருக்கிற 80% பிரைன், அதோட ஓனரான மெயின் ஜார்விஸ்க்குப் போயிடும். "
        "மேனேஜர்ஸோட ஓனர் மெயின் ஜார்விஸ், மெயின் ஜார்விஸுக்கு போட்டோ ரெகக்னிஷன் ஓனர் நீங்கதான்."
    )
    print(f"நீங்க: {question}")
    print(f"ஜார்விஸ்: {reply}")
    return {
        "question": question,
        "response": reply,
        "mini_total_brain_percent": 100,
        "mini_brain_percent": mc.BRIDGE.mini_brain_capacity,
        "to_main_brain_percent": mc.BRIDGE.mini_to_main_brain_share,
        "mini_owner": mc.BRIDGE.mini_owner,
        "owner_auth_mode": mc.BRIDGE.owner_auth_mode,
    }


if __name__ == "__main__":
    ask_jarvis_about_assistant()

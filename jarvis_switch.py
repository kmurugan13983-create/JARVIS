import json
from pathlib import Path
from datetime import datetime, timezone

STATE_FILE = Path.home() / "JARVIS" / "exports" / "main_jarvis_app_bundle" / "jarvis_switch_state.json"
STATE_FILE.parent.mkdir(parents=True, exist_ok=True)


def load_state() -> dict:
    if not STATE_FILE.exists():
        default_state = {
            "app_name": "Main JARVIS Controller",
            "jarvis_power": "OFF",
            "first_run_done": False,
            "owner_name": "",
            "face_verified": False,
            "reboot_personal_confirmed": False,
        }
        STATE_FILE.write_text(json.dumps(default_state, ensure_ascii=False, indent=2), encoding="utf-8")
        return default_state
    return json.loads(STATE_FILE.read_text(encoding="utf-8"))


def save_state(state: dict) -> None:
    state["updated_at"] = datetime.now(timezone.utc).isoformat()
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def verify_face_lock(face_match: bool) -> bool:
    if face_match:
        print("ஜார்விஸ்: ஃபேஸ் லாக் வழியா நீங்கதான் ஓனர்னு உறுதி செஞ்சுட்டேன்.")
        return True
    print("ஜார்விஸ்: ஃபேஸ் லாக் சரிவரல! அணுகல் அனுமதிக்கப்படல.")
    return False


def handle_switch(
    action: str,
    owner_name: str = "",
    face_match: bool = True,
    personal_work_yes: bool = False,
) -> dict:
    state = load_state()
    mode = action.strip().upper()

    if mode == "OFF":
        state["jarvis_power"] = "OFF"
        save_state(state)
        print("ஜார்விஸ்: பேக்ரவுண்ட்ல என்னை ஆஃப் பண்ணிட்டீங்க! இனி நான் பேச மாட்டேன்.")
        return state

    if mode == "ON":
        state["jarvis_power"] = "ON"

        if not state.get("first_run_done", False):
            name = owner_name.strip() or "சார்"
            state["owner_name"] = name
            if verify_face_lock(face_match):
                state["face_verified"] = True
                state["first_run_done"] = True
                save_state(state)
                print(f"ஜார்விஸ்: வணக்கம் {name}! ஆரம்ப செட்டப் முடிஞ்சுச்சு.")
            else:
                state["face_verified"] = False
                save_state(state)
            return state

        if not state.get("reboot_personal_confirmed", False):
            if personal_work_yes:
                state["reboot_personal_confirmed"] = True
                save_state(state)
                print(f"ஜார்விஸ்: ஓகே {state.get('owner_name') or 'சார்'}! இனி எந்த கேள்வியும் கேட்காம ஜாலியா பேசலாம்.")
            else:
                save_state(state)
                print("ஜார்விஸ்: ஏன் ஆஃப் பண்ணி வச்சீங்க? ஏதாவது பர்சனல் வேலையா?")
            return state

        save_state(state)
        print(f"ஜார்விஸ்: ஜாலியா பேசுவோம் {state.get('owner_name') or 'சார்'}!")
        return state

    return state

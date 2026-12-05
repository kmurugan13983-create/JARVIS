import json
import re
import subprocess
from pathlib import Path

PROFILE_PATH = Path("data/jarvis_profile.json")


def _clean_spoken(text: str) -> str:
    s = str(text)
    s = re.sub(r"[#*_~`•▶■◆★☆🔥👍👎📋📤🔄⚙️🛠️]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def _say(msg: str, pitch: str = "1.0", speak_fn=None):
    clean = _clean_spoken(msg)
    if not clean:
        return
    print(f"JARVIS: {clean}")
    if callable(speak_fn):
        try:
            speak_fn(clean)
            return
        except Exception:
            pass
    try:
        subprocess.run(
            ["termux-tts-speak", "-l", "ta-IN", "-p", str(pitch), clean],
            timeout=60,
            check=False,
        )
    except Exception as e:
        print(f"⚠️ TTS error: {e}")


def _listen(voice_fn=None) -> str:
    if callable(voice_fn):
        try:
            out = voice_fn()
            if out:
                return str(out).strip()
        except Exception:
            pass
    try:
        res = subprocess.run(
            ["termux-speech-to-text"],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            return res.stdout.strip()
    except Exception:
        pass
    try:
        return input("பதில் (Voice அல்லது Type): ").strip()
    except EOFError:
        return ""


def _parse_name_choice(reply: str, current_name: str = "JARVIS") -> str:
    r = (reply or "").strip()
    low = r.lower()
    if not r:
        return current_name
    if any(k in low for k in ["same", "keep", "jarvis", "வேண்டாம்", "போதும்", "இப்படியே", "அதே"]):
        if "மாத்து" not in r and "மாற்று" not in r and "change" not in low:
            return "JARVIS"
    # "என் பேரு ..." அல்லது "பேரு ..." என வந்தால் பெயரை எடுக்க முயற்சி
    cleaned = re.sub(r"^(என்\s*பேரு|பேரு|பெயர்|name\s*is|call\s*me)\s*", "", r, flags=re.IGNORECASE).strip()
    return cleaned if cleaned else current_name


def _parse_voice_mode(reply: str, current_mode: str = "male") -> str:
    r = (reply or "").strip()
    low = r.lower()
    if any(k in r for k in ["பெண்", "lady", "girl", "woman", "female"]) or any(k in low for k in ["female", "woman", "girl"]):
        return "female"
    if any(k in r for k in ["ஆண்", "man", "boy", "male", "gentleman"]) or any(k in low for k in ["male", "man", "boy"]):
        return "male"
    return current_mode


def run_first_run_setup(voice_fn=None, speak_fn=None, force: bool = False) -> dict:
    PROFILE_PATH.parent.mkdir(parents=True, exist_ok=True)
    profile = {
        "assistant_name": "JARVIS",
        "voice_mode": "male",
        "setup_completed": False,
    }
    if PROFILE_PATH.exists():
        try:
            loaded = json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                profile.update(loaded)
        except Exception:
            pass

    if profile.get("setup_completed") and not force:
        return profile

    _say(
        "வணக்கம் சார். என் பேரு ஜார்விஸ்னு இப்படியே இருந்தா போதுமா, இல்ல பேரு மாத்தணுமா?",
        pitch="1.0",
        speak_fn=speak_fn,
    )
    name_ans = _listen(voice_fn=voice_fn)
    print("You (Name):", name_ans)
    chosen_name = _parse_name_choice(name_ans, profile.get("assistant_name", "JARVIS"))
    profile["assistant_name"] = chosen_name
    _say(f"சரி சார், என் பெயர் {chosen_name} என்று அமைக்கப்பட்டுள்ளது.", pitch="1.0", speak_fn=speak_fn)

    _say(
        "அடுத்தது குரல் வந்து ஆண் குரல் வேணுமா, பெண் குரல் வேணுமா?",
        pitch="1.0",
        speak_fn=speak_fn,
    )
    voice_ans = _listen(voice_fn=voice_fn)
    print("You (Voice):", voice_ans)
    chosen_voice = _parse_voice_mode(voice_ans, profile.get("voice_mode", "male"))
    profile["voice_mode"] = chosen_voice

    preview_pitch = "1.25" if chosen_voice == "female" else "0.95"
    voice_label = "பெண் குரல்" if chosen_voice == "female" else "ஆண் குரல்"
    _say(f"சரி சார், {voice_label} அமைக்கப்பட்டுள்ளது.", pitch=preview_pitch, speak_fn=speak_fn)

    profile["setup_completed"] = True
    PROFILE_PATH.write_text(json.dumps(profile, ensure_ascii=False, indent=2), encoding="utf-8")
    return profile

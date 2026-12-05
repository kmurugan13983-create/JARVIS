import json
from pathlib import Path

P = Path("data/jarvis_profile.json")
VOICES = {
    "male": ("1.0", "1.0"),
    "female": ("1.3", "1.05"),
    "boy": ("1.45", "1.15"),
    "man": ("0.85", "0.95"),
    "cartoon": ("1.6", "1.2"),
}

def load_profile():
    P.parent.mkdir(parents=True, exist_ok=True)
    if P.exists():
        return json.loads(P.read_text(encoding="utf-8"))
    d = {"name": "JARVIS", "voice": "male"}
    P.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    return d

def set_name(new_name):
    d = load_profile()
    d["name"] = new_name.strip() or "JARVIS"
    P.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    return d

def set_voice(v):
    d = load_profile()
    v = v.strip().lower()
    if v in VOICES:
        d["voice"] = v
        P.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    return d

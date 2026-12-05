import re
from modules.voice_profiles import set_name, set_voice, load_profile
from modules.person_lookup import run_lookup, find_phone, track_by_phone

def handle_voice(text):
    t = (text or "").strip()
    low = t.lower()

    m = re.search(r"(?:உன் பேரு|பேரு|name)\s*(?:இனி|மாத்து|மாற்றவும்)?\s*[:\-]?\s*(.+)", t, re.I)
    if m and ("மாத்து" in low or "மாற்ற" in low or "பேரு" in low or "name" in low):
        new_name = re.split(r"\s+(?:மாத்து|மாற்றவும்|ஆக்கு)\s*$", m.group(1).strip(), flags=re.I)[0]
        p = set_name(new_name)
        return f"பேரு {p['name']} என மாற்றப்பட்டது."

    for key, label in [
        ("female", "பெண் குரல்"), ("பெண்", "பெண் குரல்"),
        ("boy", "சின்ன பையன் குரல்"), ("சின்ன பையன்", "சின்ன பையன் குரல்"),
        ("man", "பெரிய பையன் குரல்"), ("பெரிய பையன்", "பெரிய பையன் குரல்"),
        ("cartoon", "கார்ட்டூன் குரல்"), ("கார்ட்டூன்", "கார்ட்டூன் குரல்"),
        ("male", "ஆண் குரல்"), ("ஆண்", "ஆண் குரல்"),
    ]:
        if key in low and ("குரல்" in t or "voice" in low or "மாத்து" in low):
            set_voice(key)
            return f"{label} மாற்றப்பட்டது."

    ph = re.search(r"(\+?\d[\d\s\-]{7,14}\d)", t)
    if ph and ("டிராக்" in t or "track" in low or "எங்க" in t or "இடம்" in t):
        return track_by_phone(ph.group(1))

    if "போன் நம்பர்" in t or "நம்பர்" in t or "phone" in low:
        name_part = re.sub(r"(போன் நம்பர்|நம்பர்|எடு|தேடு|சொல்லு|phone|number)", "", t, flags=re.I).strip()
        return find_phone(query=name_part)

    init_m = re.search(r"\b([a-zA-Z])\s*(?:ல|-ல|இல்)\s*([a-zA-Z0-9\u0B80-\u0BFF]+)", t)
    if init_m:
        return run_lookup(init_m.group(2), initial=init_m.group(1), show_detail=True)

    person_m = re.search(r"([a-zA-Z0-9\u0B80-\u0BFF]+)\s*(?:போட்டோ|photo|டீடைல்|detail|விவரம்|தேடு)", t, re.I)
    if person_m:
        return run_lookup(person_m.group(1), show_detail=True)

    return {"profile": load_profile(), "text": t}

def listen_and_speak(prompt="கேட்கிறேன்:"):
    import subprocess, shutil
    if shutil.which("termux-speech-to-text"):
        out=subprocess.run(["termux-speech-to-text"],capture_output=True,text=True,check=False).stdout.strip()
    else:
        out=input(prompt+" ").strip()
    return out

import json, shutil, subprocess
from pathlib import Path

def speak_voice(text: str) -> None:
    print(f"ஜார்விஸ் (வாய்ஸ்): {text}")
    if shutil.which("termux-tts-speak"):
        subprocess.run(["termux-tts-speak", "-l", "ta", text], check=False)
    elif shutil.which("espeak"):
        subprocess.run(["espeak", text], check=False)

def listen_voice(retries: int = 2) -> str:
    if not shutil.which("termux-speech-to-text"):
        return ""
    for attempt in range(1, retries + 1):
        res = subprocess.run(["termux-speech-to-text"], capture_output=True, text=True, check=False)
        heard = res.stdout.strip()
        if not heard or "ERROR" in heard.upper():
            if attempt < retries:
                speak_voice("சார், குரல் சரியா கேட்கல. இப்போ மறுபடியும் பேசுங்க.")
            continue
        print(f"நீங்க (வாய்ஸ்): {heard}")
        return heard
    return ""

def run_voice_jarvis() -> None:
    cfg_path = Path("app_config.json")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}
    cfg["voice_only_mode"] = True
    cfg["jarvis_speaks_aloud"] = True
    cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
    speak_voice("வணக்கம் சார்! நான் இப்போ முழு வாய்ஸ் கண்ட்ரோல் மோடுல இருக்கேன். நீங்க பேசுங்க, நான் வாயாலயே பதில் சொல்றேன். நீங்கதான் ஓனர்!")
    cmd = listen_voice(retries=2)
    if not cmd:
        speak_voice("சார், இப்போ எந்தக் குரலும் தெளிவா கேட்கல. தேவைப்படும்போது மறுபடியும் கூப்பிடுங்க.")
        return
    if "நிறுத்து" in cmd or "stop" in cmd.lower():
        speak_voice("சரி சார், வாய்ஸ் கண்ட்ரோலை நிறுத்துறேன்.")
    else:
        speak_voice(f"நீங்க சொன்னது எனக்குக் கேட்டுச்சு சார்: {cmd}. லெஜெண்ட் ஆப் முழு வாய்ஸ் கண்ட்ரோல்ல தயாரா இருக்கு!")

if __name__ == "__main__":
    run_voice_jarvis()

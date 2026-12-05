import shutil, subprocess

def speak(msg: str) -> None:
    print(f"ஜார்விஸ்: {msg}")
    if shutil.which("termux-tts-speak"):
        subprocess.run(["termux-tts-speak", "-l", "ta", msg], check=False)

def listen() -> str:
    if not shutil.which("termux-speech-to-text"):
        return ""
    res = subprocess.run(["termux-speech-to-text"], capture_output=True, text=True, check=False)
    out = res.stdout.strip()
    if not out or "ERROR" in out.upper() or "too many arguments" in out.lower():
        return ""
    return out

if __name__ == "__main__":
    speak("பேசுங்க சார், கவனமா கேட்குறேன்.")
    heard = listen()
    print(f"கேட்டது: {heard}")
    if not heard:
        speak("ஒண்ணும் தெளிவா கேட்கல சார்.")
    elif any(w in heard for w in ["பயன்படு", "பயன்படும்", "பயன்படுவே", "எதுக்கு", "யூஸ்"]) or "use" in heard.lower():
        speak("நான் உங்களுக்கு உதவவும், கமாண்டுகளை இயக்கவும், ஆப் மற்றும் கோடிங் வேலைகளைச் செய்யவும் பயன்படுவேன் சார்.")
    else:
        speak(f"நீங்க {heard} னு சொன்னீங்க சார்.")

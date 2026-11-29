import re

def run_voice_control(voice, chat, speak):
    active = True
    speak("JARVIS Voice Control தொடங்கியது. கட்டளைகளைச் சொல்லுங்கள்.")

    while True:
        print("\n🎤 JARVIS VOICE CONTROL: Listening...")
        command = voice()

        if not command:
            continue

        q = command.lower().strip()
        q = re.sub(r"[^\w\s]", " ", q)
        q = " ".join(q.split())
        words = q.split()

        print("You:", command)

        has_jarvis = any(x in q for x in ["jarvis", "ஜார்விஸ்"])

        # OFF: speech recognition may hear "of" instead of "off"
        if has_jarvis and (
            any(x in words for x in ["off", "of", "shutdown", "exit", "stop"])
            or any(x in q for x in ["ஆஃப்", "நிறுத்து", "மூடு"])
        ):
            speak("JARVIS ஆஃப் செய்யப்படுகிறது. Goodbye Sir.")
            return True

        if has_jarvis and (
            "sleep" in words or "தூங்கு" in q
        ):
            active = False
            speak("Sleep Mode ON. Wake Up கட்டளைக்காக காத்திருக்கிறேன்.")
            continue

        if (
            (has_jarvis and any(x in q for x in ["wake up", "on", "எழுந்திரு", "ஆன்"]))
            or "wake up jarvis" in q
        ):
            active = True
            speak("JARVIS மீண்டும் செயல்படுகிறது.")
            continue

        if not active:
            speak("நான் Sleep Mode-ல் இருக்கிறேன். Wake Up சொல்லுங்கள்.")
            continue

        response = chat(command)
        if response:
            speak(str(response))

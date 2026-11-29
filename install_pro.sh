#!/data/data/com.termux/files/usr/bin/bash
set -e

echo "===== JARVIS PRO INSTALLER ====="

mkdir -p backup ~/.config/jarvis

if [ -f jarvis.py ]; then
    cp -p jarvis.py backup/jarvis_before_pro.py.bak
fi

pkg update -y
pkg install python termux-api -y

cat > jarvis.py <<'PY'
import os
import json
import urllib.request
import urllib.error
import subprocess
from pathlib import Path
from getpass import getpass

CONFIG = Path.home() / ".config/jarvis/config.json"
MEMORY = Path.home() / ".config/jarvis/memory.json"
BASE = "https://openrouter.ai/api/v1"

def load(path, default):
    try:
        return json.loads(path.read_text())
    except Exception:
        return default

def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False))
    os.chmod(path, 0o600)

config = load(CONFIG, {})
memory = load(MEMORY, [])

def speak(message):
    print("\n🤖 JARVIS:", message)
    try:
        subprocess.run(
            ["termux-tts-speak", message],
            timeout=60
        )
    except Exception:
        pass

def get_key():
    key = config.get("api_key", "")
    if key:
        return key

    key = getpass("OpenRouter API Key: ").strip()
    if not key.startswith("sk-or-"):
        print("Invalid API key format")
        return ""

    config["api_key"] = key
    save(CONFIG, config)
    return key

def api(url, data=None):
    key = get_key()
    if not key:
        return {}

    headers = {
        "Authorization": "Bearer " + key,
        "Content-Type": "application/json"
    }

    body = json.dumps(data).encode() if data else None
    req = urllib.request.Request(
        url, data=body, headers=headers
    )

    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())

def choose_model():
    try:
        result = api(BASE + "/models")
        models = result.get("data", [])

        free = [
            m["id"] for m in models
            if ":free" in m.get("id", "")
        ]

        print("\nFREE AI MODELS")
        for i, name in enumerate(free[:30], 1):
            print(i, name)

        choice = input("Select number: ").strip()

        if choice.isdigit() and 1 <= int(choice) <= min(30, len(free)):
            config["model"] = free[int(choice)-1]
            save(CONFIG, config)
            print("Model selected:", config["model"])
        else:
            print("Invalid selection")

    except Exception as e:
        print("Model Error:", e)

def ask_ai(question):
    try:
        model = config.get("model", "openrouter/free")

        messages = [{
            "role": "system",
            "content": (
                "You are JARVIS PRO. You are an expert in "
                "Tamil, English, Android, mobile gaming, "
                "Roblox, Python and YouTube. Answer in the "
                "language used by the user."
            )
        }]

        messages += memory[-10:]
        messages.append({"role": "user", "content": question})

        result = api(
            BASE + "/chat/completions",
            {
                "model": model,
                "messages": messages
            }
        )

        answer = result["choices"][0]["message"]["content"]

        memory.extend([
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer}
        ])

        save(MEMORY, memory[-100:])
        return answer

    except urllib.error.HTTPError as e:
        return "API Error: " + str(e.code) + " " + e.read().decode(errors="replace")[:300]
    except Exception as e:
        return "Connection Error: " + str(e)

def voice():
    try:
        result = subprocess.run(
            ["termux-speech-to-text"],
            capture_output=True,
            text=True,
            timeout=60
        )
        return result.stdout.strip()
    except Exception:
        return ""

def android(command):
    actions = {
        "wifi": "android.settings.WIFI_SETTINGS",
        "bluetooth": "android.settings.BLUETOOTH_SETTINGS",
        "settings": "android.settings.SETTINGS",
        "display": "android.settings.DISPLAY_SETTINGS",
        "sound": "android.settings.SOUND_SETTINGS",
        "battery": "android.settings.BATTERY_SAVER_SETTINGS"
    }

    action = actions.get(command.lower())
    if not action:
        return "Unsupported Android command"

    try:
        subprocess.run([
            "am", "start", "-a", action
        ], check=True, timeout=15)
        return "Settings opened: " + command
    except Exception as e:
        return str(e)

def search(query):
    import urllib.parse
    url = "https://html.duckduckgo.com/html/?q=" + urllib.parse.quote(query)

    try:
        req = urllib.request.Request(
            url, headers={"User-Agent": "Mozilla/5.0"}
        )
        with urllib.request.urlopen(req, timeout=20) as r:
            page = r.read().decode(errors="ignore")

        import re
        results = re.findall(
            r'class="result__a"[^>]*>(.*?)</a>',
            page
        )

        return "\n".join(
            re.sub("<.*?>", "", x) for x in results[:5]
        ) or "No search results"

    except Exception as e:
        return "Search Error: " + str(e)

def main():
    speak("வணக்கம் சார். JARVIS PRO தயாராக உள்ளது.")

    while True:
        print("""
===== JARVIS PRO =====
1. Text AI
2. Voice AI
3. Change AI Model
4. Internet Search
5. Android Control
6. Exit
""")

        choice = input("Select: ").strip()

        if choice == "1":
            q = input("You: ").strip()
            if q.lower() in ("exit", "quit"):
                break
            speak(ask_ai(q))

        elif choice == "2":
            speak("பேசுங்கள் சார்")
            q = voice()
            print("You:", q)
            if q:
                speak(ask_ai(q))

        elif choice == "3":
            choose_model()

        elif choice == "4":
            q = input("Search: ")
            speak(search(q))

        elif choice == "5":
            q = input("wifi/bluetooth/settings/display/sound/battery: ")
            speak(android(q))

        elif choice == "6":
            speak("Goodbye Sir")
            break

        else:
            print("Invalid option")

if __name__ == "__main__":
    main()
PY

chmod 700 jarvis.py
echo "===== JARVIS PRO INSTALLED ====="

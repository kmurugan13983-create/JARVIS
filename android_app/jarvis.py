import os
import json
import time
import urllib.request
import urllib.error
import urllib.parse
import subprocess
import re
from pathlib import Path

ROOT = Path(os.environ.get("JARVIS_DATA_DIR", str(Path.home() / ".config" / "jarvis")))
CONFIG = ROOT / "config.json"
MEMORY = ROOT / "memory.json"
GEMINI_KEY = ROOT / "gemini_key"
OPENROUTER_KEY = ROOT / "openrouter_key"

ROOT.mkdir(parents=True, exist_ok=True)
os.chmod(ROOT, 0o700)

GEMINI_MODEL = "gemini-3.5-flash-lite"
OPENROUTER_MODEL = "openrouter/free"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/models/"
OPENROUTER_URL = "https://openrouter.ai/api/v1"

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

VOICE_MODE = "male"

def speak(message):
    global VOICE_MODE
    text = str(message)
    low = text.lower()
    if any(x in low for x in ["பெண் குரல்", "female voice", "switch to female"]):
        VOICE_MODE = "female"
    elif any(x in low for x in ["ஆண் குரல்", "male voice", "switch to male"]):
        VOICE_MODE = "male"
    pitch = "1.35" if VOICE_MODE == "female" else "0.8"
    print("\n🤖 JARVIS:", text)
    try:
        subprocess.run(["termux-tts-speak", "-l", "ta-IN", "-p", pitch, text], timeout=60, check=False)
    except Exception as e:
        print("TTS Error:", e)


def read_gemini_key():
    try:
        return GEMINI_KEY.read_text().strip()
    except Exception:
        return ""

def write_secret(path, key):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(key.strip())
    os.chmod(path, 0o600)


def get_provider_settings():
    legacy_key = config.get("api_key", "")
    return {
        "provider": config.get("provider", "auto"),
        "gemini_configured": bool(read_gemini_key()),
        "openrouter_configured": bool(
            OPENROUTER_KEY.exists() or legacy_key
        ),
    }


def save_provider_settings(provider, gemini_key="", openrouter_key=""):
    provider = str(provider).strip().lower()

    if provider not in ("auto", "gemini", "openrouter"):
        raise ValueError("Invalid AI provider")

    gemini_key = str(gemini_key).strip()
    openrouter_key = str(openrouter_key).strip()

    if openrouter_key and not openrouter_key.startswith("sk-or-"):
        raise ValueError("OpenRouter key must start with sk-or-")

    if gemini_key:
        write_secret(GEMINI_KEY, gemini_key)

    if openrouter_key:
        write_secret(OPENROUTER_KEY, openrouter_key)

    # Migrate an older OpenRouter key without displaying it.
    legacy_key = config.get("api_key", "")
    if legacy_key and not OPENROUTER_KEY.exists():
        write_secret(OPENROUTER_KEY, legacy_key)

    config.pop("api_key", None)
    config["provider"] = provider
    save(CONFIG, config)


def get_openrouter_key():
    try:
        key = OPENROUTER_KEY.read_text().strip()
        if key:
            return key
    except Exception:
        pass

    # Backward compatibility with older configuration.
    key = config.get("api_key", "").strip()
    if key:
        write_secret(OPENROUTER_KEY, key)
        config.pop("api_key", None)
        save(CONFIG, config)
        return key

    return ""

def http_post(url, payload, headers):
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode(),
        headers=headers,
        method="POST"
    )

    with urllib.request.urlopen(req, timeout=60) as response:
        return json.loads(response.read().decode())

def gemini_ai(question):
    key = read_gemini_key()

    if not key:
        raise RuntimeError("Gemini API key not found")

    url = GEMINI_URL + GEMINI_MODEL + ":generateContent"

    history = memory[-10:]
    conversation = []

    for item in history:
        role = item.get("role")
        content = item.get("content", "")
        if role in ("user", "assistant") and content:
            conversation.append({
                "role": "user" if role == "user" else "model",
                "parts": [{"text": content}]
            })

    conversation.append({
        "role": "user",
        "parts": [{"text": question}]
    })

    payload = {
        "systemInstruction": {
            "parts": [{
                "text": (
                    "You are JARVIS PRO ULTRA, an intelligent "
                    "Tamil and English assistant. Help with Android, "
                    "gaming, Roblox, Python and YouTube creation. "
                    "Answer in the user's language. Think deeply before answering. Understand context and user intent. Give accurate, useful, practical answers in natural Tamil or the users language. Be an expert in Android, Termux, Python programming, mobile gaming, Roblox, YouTube creation and troubleshooting. Explain difficult tasks step by step. Preserve existing code when suggesting fixes. Use conversation memory when relevant. Admit uncertainty and never invent facts. Never reveal API keys or private data."
                )
            }]
        },
        "contents": conversation,
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 2048
        }
    }

    result = None
    last_error = None

    for attempt in range(3):
        try:
            result = http_post(
                url,
                payload,
                {
                    "Content-Type": "application/json",
                    "x-goog-api-key": key
                }
            )
            break

        except urllib.error.HTTPError as e:
            last_error = e.read().decode(errors="replace")
            if e.code not in (429, 500, 502, 503, 504):
                raise RuntimeError(
                    "Gemini HTTP " + str(e.code) + ": " + last_error[:300]
                )
            if attempt < 2:
                time.sleep(2 ** (attempt + 1))

    if result is None:
        raise RuntimeError("Gemini unavailable: " + str(last_error)[:300])

    candidates = result.get("candidates", [])
    if not candidates:
        raise RuntimeError("Gemini returned no response")

    parts = candidates[0].get("content", {}).get("parts", [])
    answer = "\n".join(
        p.get("text", "") for p in parts if p.get("text")
    )

    if not answer:
        raise RuntimeError("Gemini returned empty response")

    return answer

def openrouter_ai(question):
    key = get_openrouter_key()

    if not key:
        raise RuntimeError("OpenRouter API key unavailable")

    messages = [{
        "role": "system",
        "content": (
            "You are JARVIS PRO ULTRA. Expert in Tamil, English, "
            "Android, mobile gaming, Roblox, Python and YouTube. "
            "Respond in the user's language. Think deeply before answering. Understand context and user intent. Give accurate, useful, practical answers in natural Tamil or the users language. Be an expert in Android, Termux, Python programming, mobile gaming, Roblox, YouTube creation and troubleshooting. Explain difficult tasks step by step. Preserve existing code when suggesting fixes. Use conversation memory when relevant. Admit uncertainty and never invent facts. Never reveal API keys or private data."
        )
    }]

    messages.extend(memory[-10:])
    messages.append({"role": "user", "content": question})

    result = http_post(
        OPENROUTER_URL + "/chat/completions",
        {
            "model": config.get("openrouter_model", OPENROUTER_MODEL),
            "messages": messages
        },
        {
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
            "HTTP-Referer": "https://localhost",
            "X-Title": "JARVIS PRO ULTRA"
        }
    )

    choices = result.get("choices", [])
    if not choices:
        raise RuntimeError(str(result.get("error", result))[:300])

    answer = choices[0]["message"].get("content", "")

    if isinstance(answer, list):
        answer = " ".join(
            x.get("text", "") for x in answer
            if isinstance(x, dict)
        )

    if not answer:
        raise RuntimeError("OpenRouter returned empty response")

    return answer

def ask_ai(question):
    provider = config.get("provider", "auto")

    if config.get("offline", False):
        return (
            "Offline Mode is enabled. Internet AI is disabled. "
            "Turn Offline Mode off to use Gemini or OpenRouter."
        )

    if provider in ("auto", "gemini"):
        try:
            answer = gemini_ai(question)
            config["last_provider"] = "Gemini"
            save(CONFIG, config)
            return answer
        except Exception as e:
            print("\nGemini unavailable:", str(e)[:250])

            if provider == "gemini":
                return "Gemini Error: " + str(e)

    if provider in ("auto", "openrouter"):
        try:
            answer = openrouter_ai(question)
            config["last_provider"] = "OpenRouter"
            save(CONFIG, config)
            return answer
        except Exception as e:
            return "OpenRouter Error: " + str(e)[:400]

    return "No available AI provider."

def save_chat(question, answer):
    memory.extend([
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer}
    ])
    save(MEMORY, memory[-200:])



def chat(question):
    from modules.knowledge_brain import offline_answer, learn

    question = str(question).strip()
    if not question:
        return "சார், உங்கள் கேள்வியைச் சொல்லுங்கள்."

    # BRAIN 1: OFFLINE KNOWLEDGE
    known = offline_answer(question)
    if known:
        return known

    # Offline mode: never pretend to know unknown information
    if config.get("offline", False):
        return (
            "சார், இந்தக் கேள்விக்கான பதில் Offline Database-ல் இல்லை. "
            "Internet AI பயன்படுத்த Offline Mode-ஐ OFF செய்யுங்கள்."
        )

    # BRAIN 2: AI ENGINE
    try:
        answer = ask_ai(question)

        if answer and not answer.startswith((
            "Gemini Error:", "OpenRouter Error:",
            "No available", "Offline Mode"
        )):
            save_chat(question, answer)
            learn(question, answer)
            return answer
    except Exception as e:
        print("AI Brain Error:", str(e)[:200])

    # BRAIN 3: INTERNET SEARCH FALLBACK
    try:
        findings = search(question)

        if findings and not findings.startswith(
            ("Search Error:", "No search results")
        ):
            return (
                "சார், AI தற்போது கிடைக்கவில்லை. "
                "இணையத் தேடல் முடிவுகள் இதோ:\n" + findings
            )
    except Exception as e:
        print("Search fallback error:", str(e)[:200])

    return (
        "மன்னிக்கவும் சார். தற்போது Offline Knowledge, "
        "AI மற்றும் Internet Search மூன்றிலும் பதில் கிடைக்கவில்லை."
    )

def voice():
    for attempt in range(2):
        try:
            result = subprocess.run(
                ["termux-speech-to-text"],
                capture_output=True,
                text=True,
                timeout=60
            )
            text = (result.stdout or "").strip()
            error = (result.stderr or "").strip()
            if text and not text.startswith(("ERROR", "Exception")):
                return text
            if attempt == 0:
                print("குரல் தெளிவாக கிடைக்கவில்லை. மீண்டும் பேசுங்கள் சார்.")
        except subprocess.TimeoutExpired:
            print("Voice Error: நேரம் முடிந்தது.")
        except FileNotFoundError:
            print("Voice Error: Termux:API நிறுவப்பட்டுள்ளதா எனச் சரிபார்க்கவும்.")
            return ""
        except Exception as e:
            print("Voice Error:", e)
            return ""
    return ""


def android(command):
    command = str(command).lower().strip()
    command = command.replace("-", " ").replace("_", " ")
    command = re.sub(
        r"\b(jarvis|please|open|launch|start|go to|போடு|திற|திறக்க|செய்)\b",
        " ", command
    )
    command = re.sub(r"\s+", " ", command).strip()

    aliases = {
        "bluetooth": "bluetooth",
        "blue tooth": "bluetooth",
        "ப்ளூடூத்": "bluetooth",
        "wifi": "wifi",
        "wi fi": "wifi",
        "வைபை": "wifi",
        "camera": "camera",
        "கேமரா": "camera",
        "location": "location",
        "இடம்": "location",
        "date": "date",
        "time": "date",
        "accessibility": "accessibility",
        "youtube": "youtube",
        "யூடியூப்": "youtube",
        "chrome": "chrome",
        "settings": "settings",
        "display": "display",
        "sound": "sound",
        "battery": "battery"
    }

    target = next(
        (value for key, value in sorted(
            aliases.items(), key=lambda item: len(item[0]), reverse=True
        ) if key in command),
        command
    )

    actions = {
        "settings": "android.settings.SETTINGS",
        "display": "android.settings.DISPLAY_SETTINGS",
        "sound": "android.settings.SOUND_SETTINGS",
        "battery": "android.settings.BATTERY_SAVER_SETTINGS",
        "location": "android.settings.LOCATION_SOURCE_SETTINGS",
        "date": "android.settings.DATE_SETTINGS",
        "accessibility": "android.settings.ACCESSIBILITY_SETTINGS",
        "camera": "android.media.action.STILL_IMAGE_CAMERA"
    }

    websites = {
        "youtube": "https://www.youtube.com",
        "chrome": "https://www.google.com"
    }

    if target not in actions and target not in websites and target not in ("wifi", "bluetooth"):
        return "Command not supported: " + command

    print("\nJARVIS: " + target + " செயல்பாட்டைத் தொடரலாமா?")
    answer = input("YES / NO: ").strip().lower()

    if answer not in ("yes", "y", "ஆம்", "ஆமாம்", "சரி", "ok", "okay"):
        return "சரி சார். அனுமதி வழங்கப்படவில்லை. செயல் ரத்து செய்யப்பட்டது."

    try:
        if target == "wifi":
            result = subprocess.run(
                ["am", "start", "-a",
                 "android.settings.panel.action.INTERNET_CONNECTIVITY"],
                timeout=15, capture_output=True, text=True
            )
            if result.returncode != 0:
                subprocess.run(
                    ["am", "start", "-a", "android.settings.WIFI_SETTINGS"],
                    timeout=15, check=True
                )
            return "Wi-Fi panel opened. Select your network and connect."

        if target == "bluetooth":
            result = subprocess.run(
                ["am", "start", "-a",
                 "android.settings.panel.action.BLUETOOTH"],
                timeout=15, capture_output=True, text=True
            )
            if result.returncode != 0:
                subprocess.run(
                    ["am", "start", "-a", "android.settings.BLUETOOTH_SETTINGS"],
                    timeout=15, check=True
                )
            return "Bluetooth panel opened. Select your device and complete pairing."

        if target in websites:
            subprocess.run(
                ["am", "start", "-a", "android.intent.action.VIEW",
                 "-d", websites[target]],
                timeout=15, check=True
            )
            return "Opened " + target + " in browser"

        subprocess.run(
            ["am", "start", "-a", actions[target]],
            timeout=15, check=True
        )
        return "Opened " + target + " settings"

    except Exception as e:
        return "Android Error: " + str(e)

def search(query):
    url = (
        "https://html.duckduckgo.com/html/?q="
        + urllib.parse.quote(query)
    )

    try:
        req = urllib.request.Request(
            url,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(req, timeout=20) as r:
            page = r.read().decode(errors="ignore")

        results = re.findall(
            r'class="result__a"[^>]*>(.*?)</a>',
            page
        )

        return "\n".join(
            re.sub(r"<.*?>", "", x) for x in results[:5]
        ) or "No search results."

    except Exception as e:
        return "Search Error: " + str(e)

def diagnostics():
    from modules.knowledge_brain import knowledge_count
    print("Knowledge Entries:", knowledge_count())
    print("\n===== JARVIS DIAGNOSTICS =====")
    print("Python:", __import__("sys").version.split()[0])
    print("Gemini Key:", "AVAILABLE" if read_gemini_key() else "MISSING")
    print("OpenRouter Key:", "AVAILABLE" if config.get("api_key") else "NOT SAVED")
    print("Memory File:", MEMORY.exists())
    print("Provider:", config.get("provider", "auto"))
    print("Offline Mode:", config.get("offline", False))
    print("Last AI:", config.get("last_provider", "Not tested"))
    print("================================")

def choose_provider():
    print("""
1. Automatic (Gemini + OpenRouter Backup)
2. Gemini Only
3. OpenRouter Only
""")
    choice = input("Select AI Provider: ").strip()

    options = {
        "1": "auto",
        "2": "gemini",
        "3": "openrouter"
    }

    if choice in options:
        config["provider"] = options[choice]
        save(CONFIG, config)
        print("Provider saved:", options[choice])
    else:
        print("Invalid selection")

def gaming_brain():
    q = input("Gaming Question: ").strip()
    if q:
        speak(chat(
            "Act as Gaming Super Brain. Give detailed gaming "
            "strategies, tips and explanations: " + q
        ))

def youtube_assistant():
    print("""
===== JARVIS YOUTUBE CREATOR 2.0 =====

You can ask for:
1. 10 Gaming / Roblox video ideas
2. Full YouTube video script
3. SEO titles and descriptions
4. Thumbnail design ideas
5. Tags and hashtags
6. YouTube Shorts ideas
7. Complete video content plan
""")

    q = input("YouTube Creator Request: ").strip()

    if not q:
        print("Please enter your YouTube request.")
        return

    prompt = (
        "Act as an expert YouTube Gaming Creator Assistant. "
        "Help create engaging content for a gaming YouTube channel. "
        "Focus on Roblox and mobile gaming when relevant. "
        "Respond in natural Tamil unless another language is requested. "
        "When asked for video ideas, provide exactly 10 numbered ideas. "
        "For scripts, include a strong hook, introduction, main content, "
        "viewer engagement and ending. "
        "For SEO, provide clickable titles, a detailed description, "
        "relevant tags and hashtags. "
        "For thumbnails, describe the layout, text, colors and visual focus. "
        "For Shorts, provide short hooks and concise scripts. "
        "Do not claim a game or trend is currently popular without evidence. "
        "Make the answer practical and ready to use. "
        "User request: " + q
    )

    try:
        result = chat(prompt)
        speak(result)
    except Exception as e:
        print("YouTube Assistant Error:", e)


def toggle_offline():
    config["offline"] = not config.get("offline", False)
    save(CONFIG, config)
    print(
        "Offline Mode:",
        "ON" if config["offline"] else "OFF"
    )



def auto_engine_installer():
    import json
    import urllib.request
    import hashlib
    import shutil
    import subprocess
    import zipfile

    print("\n===== JARVIS AUTO ENGINE INSTALLER =====")
    if input("Download Godot Android Editor? YES/NO: ").strip().lower() not in ("yes", "y", "ஆம்"):
        print("Cancelled.")
        return

    try:
        req = urllib.request.Request(
            "https://api.github.com/repos/godotengine/godot/releases/latest",
            headers={"User-Agent": "JARVIS"}
        )
        with urllib.request.urlopen(req, timeout=30) as r:
            release = json.loads(r.read().decode())

        apk = next((a for a in release.get("assets", [])
                    if "android_editor" in a["name"].lower()
                    and a["name"].lower().endswith(".apk")), None)

        if not apk:
            print("Android Editor APK not found.")
            return

        total = apk["size"]
        print("Version:", release.get("tag_name"))
        print("APK:", apk["name"])
        print("Size: {:.2f} MB".format(total / 1048576))

        folder = Path.home() / "storage" / "downloads"
        if not folder.is_dir():
            folder = Path.home() / "JARVIS" / "Downloads"
        folder.mkdir(parents=True, exist_ok=True)
        dest = folder / apk["name"]

        if input("Start or resume download? YES/NO: ").strip().lower() not in ("yes", "y", "ஆம்"):
            return

        existing = dest.stat().st_size if dest.exists() else 0
        if existing > total:
            dest.unlink()
            existing = 0

        if existing == total:
            print("Download already complete.")
        else:
            headers = {"User-Agent": "JARVIS"}
            if existing:
                headers["Range"] = "bytes={}-".format(existing)
                print("Resuming from {:.1f} MB".format(existing / 1048576))
            else:
                print("Starting download...")

            req = urllib.request.Request(apk["browser_download_url"], headers=headers)
            with urllib.request.urlopen(req, timeout=120) as r:
                status = getattr(r, "status", r.getcode())
                if existing and status == 206:
                    mode = "ab"
                else:
                    mode = "wb"
                    existing = 0
                count = existing

                with dest.open(mode) as f:
                    while True:
                        data = r.read(1024 * 1024)
                        if not data:
                            break
                        f.write(data)
                        count += len(data)
                        print("\rDownloaded: {:.1f}/{:.1f} MB".format(
                            count / 1048576, total / 1048576
                        ), end="", flush=True)
            print()

        actual = dest.stat().st_size
        if actual != total:
            print("DOWNLOAD INCOMPLETE:", actual, "/", total, "bytes")
            print("Partial file kept. Run Option 17 again to resume.")
            return

        digest = apk.get("digest", "")
        if digest.startswith("sha256:"):
            h = hashlib.sha256()
            with dest.open("rb") as f:
                for chunk in iter(lambda: f.read(1024 * 1024), b""):
                    h.update(chunk)
            if h.hexdigest() != digest.split(":", 1)[1]:
                print("SHA256 VERIFICATION FAILED")
                return
            print("SHA256 VERIFICATION: PASS")

        with zipfile.ZipFile(dest, "r") as z:
            if z.testzip() is not None:
                print("APK ARCHIVE CHECK FAILED")
                return

        print("DOWNLOAD VERIFICATION: PASS")
        print("APK:", dest)

        if input("Open Android installer? YES/NO: ").strip().lower() in ("yes", "y", "ஆம்"):
            opener = shutil.which("termux-open")
            if opener:
                subprocess.run([opener, str(dest)], check=False)
                print("Confirm installation on Android.")
            else:
                print("Open APK manually:", dest)

    except Exception as e:
        print("ENGINE INSTALLER ERROR:", e)
        print("If download stopped, run Option 17 again.")


def main():
    from modules.legendary_brain import legendary_menu
    global _legendary_menu
    _legendary_menu = legendary_menu

    speak("வணக்கம் சார். JARVIS PRO ULTRA தயாராக உள்ளது.")

    while True:
        print("""
╔══════════════════════════════╗
       JARVIS PRO ULTRA
╚══════════════════════════════╝

1. Text AI
2. Voice AI
3. Change AI Provider
4. Internet Search
5. Android Control
6. Gaming Super Brain
7. YouTube Creator Assistant
8. Long-term Memory
9. System Diagnostics
10. Offline Mode ON/OFF
11. Exit
12. JARVIS INFINITY X LEGENDARY
13. AUTO GAME CREATOR
14. UNIVERSAL AUTO GAMING
15. VOICE SYSTEM CONTROL
16. PHONE TRACKER HUB
17. AUTO ENGINE INSTALLER
""")

        try:
            choice = input("Select: ").strip()
        except KeyboardInterrupt:
            print("\\nJARVIS safely shutting down...")
            break

        if not choice:
            print("Please enter a number from 1 to 17.")
            continue

        if choice == "1":
            q = input("You: ").strip()
            if q.lower() in ("exit", "quit"):
                continue
            if q:
                speak(chat(q))

        elif choice == "2":
            speak("பேசுங்கள் சார்")
            q = voice()
            print("You:", q)
            if q:
                result = android(q)
                if result.startswith("Command not supported:"):
                    speak(chat(q))
                else:
                    speak(result)

        elif choice == "3":
            choose_provider()

        elif choice == "4":
            q = input("Search: ").strip()
            if q:
                speak(search(q))

        elif choice == "5":
            q = input(
                "wifi/bluetooth/settings/display/sound/battery: "
            )
            speak(android(q))

        elif choice == "6":
            gaming_brain()

        elif choice == "7":
            youtube_assistant()

        elif choice == "8":
            print("\nSaved conversations:", len(memory) // 2)
            print("Memory file:", MEMORY)

        elif choice == "9":
            diagnostics()

        elif choice == "10":
            toggle_offline()

        elif choice == "12":
            _legendary_menu(chat)

        elif choice == "13":
            from modules.game_creator import game_creator
            game_creator()

        elif choice == "14":
            from modules.auto_gaming import auto_gaming
            auto_gaming()

        elif choice == "15":
            from modules.voice_control import run_voice_control
            if run_voice_control(voice, chat, speak):
                break

        elif choice == "16":
            from modules.phone_tracker import phone_tracker_menu
            phone_tracker_menu(speak)

        elif choice == "17":
            auto_engine_installer()

        elif choice == "11":
            speak("Goodbye Sir. JARVIS shutting down.")
            break

        else:
            print("Invalid option. Select 1 to 17.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nJARVIS: Goodbye Sir. Shutting down safely.")
    except EOFError:
        print("\nJARVIS: Input closed. Goodbye Sir.")


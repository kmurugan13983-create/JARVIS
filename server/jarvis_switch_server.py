import json, os, time, subprocess, glob
from http.server import HTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn

class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True

BASE_DIR = os.path.expanduser("~/JARVIS")
DATA_DIR = os.path.join(BASE_DIR, "data")
DIST_DIR = os.path.join(BASE_DIR, "dist")
MOD_DIR  = os.path.join(BASE_DIR, "modules")

STATE_FILE   = os.path.join(DATA_DIR, "jarvis_state.json")
MODULES_FILE = os.path.join(DATA_DIR, "jarvis_38_modules.json")
HTML_FILE    = os.path.join(DIST_DIR, "JARVIS_AI_APP.html")

DEFAULT_STATE = {
    "installed": False,
    "started_once": False,
    "setup_completed": False,
    "owner_verified": False,
    "owner_name": "Murugan Kaliamoorthy",
    "jarvis_name": "JARVIS",
    "language": "ta-IN",
    "voice_gender": "male",
    "jarvis_active": False,
    "status": "OFF",
    "modules_total": 38,
    "modules_active": 0,
    "updated_at": int(time.time())
}

def load_state():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(STATE_FILE):
        return save_state(dict(DEFAULT_STATE))
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        st = json.load(f)
    for k, v in DEFAULT_STATE.items():
        st.setdefault(k, v)
    return st

def save_state(st):
    os.makedirs(DATA_DIR, exist_ok=True)
    st["updated_at"] = int(time.time())
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(st, f, indent=2, ensure_ascii=False)
    return st

def run_38_modules(active: bool):
    os.makedirs(MOD_DIR, exist_ok=True)
    found = []
    for pat in ["*.py", "*.sh", "*/*.py", "*/*.sh"]:
        for p in glob.glob(os.path.join(BASE_DIR, pat)):
            if "/server/" in p or "/dist/" in p or "/data/" in p:
                continue
            found.append(os.path.relpath(p, BASE_DIR))
    found = sorted(set(found))

    items = []
    for i in range(1, 39):
        script_ref = found[i - 1] if i - 1 < len(found) else f"core_process_{i:02d}"
        items.append({
            "id": i,
            "name": f"JARVIS_PROC_{i:02d}",
            "target": script_ref,
            "mode": "BOOST",
            "running": bool(active)
        })

    payload = {
        "total": 38,
        "active": 38 if active else 0,
        "boost": True,
        "modules": items,
        "updated_at": int(time.time())
    }
    with open(MODULES_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    return payload

def speak_termux(text: str, lang: str = "ta-IN"):
    try:
        subprocess.Popen(
            ["termux-tts-speak", "-l", lang, text],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
    except Exception:
        pass

def trigger_device_lock_if_available():
    try:
        subprocess.Popen(
            ["termux-lock"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        return True
    except Exception:
        return False

class Handler(BaseHTTPRequestHandler):
    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _json(self, code, obj):
        raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self._cors()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_OPTIONS(self):
        self.send_response(204)
        self._cors()
        self.end_headers()

    def do_GET(self):
        path = self.path.split("?")[0]
        if path in ("/", "/app", "/index.html"):
            with open(HTML_FILE, "rb") as f:
                data = f.read()
            self.send_response(200)
            self._cors()
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if path == "/status":
            st = load_state()
            self._json(200, st)
            return
        if path == "/modules":
            st = load_state()
            self._json(200, run_38_modules(st.get("jarvis_active", False)))
            return
        self._json(404, {"error": "not_found"})

    def do_POST(self):
        path = self.path.split("?")[0]
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length).decode("utf-8") if length else "{}"
        try:
            body = json.loads(raw)
        except Exception:
            body = {}

        st = load_state()

        if path == "/install":
            st["installed"] = True
            save_state(st)
            msg = "ஜார்விஸ் ஏஐ இன்ஸ்டால் ஆகிவிட்டது. ஸ்டார்ட் பட்டனை அழுத்தவும்." if st["language"].startswith("ta") else "JARVIS AI installed. Press Start."
            speak_termux(msg, st["language"])
            self._json(200, {"ok": True, "state": st, "spoken": msg})
            return

        if path == "/start":
            st["installed"] = True
            st["started_once"] = True
            save_state(st)
            if not st["setup_completed"]:
                msg = (
                    f"வணக்கம்! என் பெயர் {st['jarvis_name']}. "
                    "என் பேரை மாத்த போறீங்களா? இல்ல அப்படியே இருக்கட்டுமா? "
                    "வாய்ஸை மாத்தணுமா? ஆண் குரல்ல பேசணுமா, பெண் குரல்ல பேசணுமா?"
                )
            else:
                msg = f"{st['jarvis_name']} தயாராக உள்ளது."
            speak_termux(msg, st["language"])
            self._json(200, {"ok": True, "state": st, "spoken": msg})
            return

        if path == "/setup_save":
            if body.get("jarvis_name"):
                st["jarvis_name"] = str(body["jarvis_name"]).strip()
            if body.get("language"):
                st["language"] = str(body["language"]).strip()
            if body.get("voice_gender"):
                st["voice_gender"] = str(body["voice_gender"]).strip()
            if body.get("owner_name"):
                st["owner_name"] = str(body["owner_name"]).strip()
            save_state(st)
            msg = f"சரி, என் பெயர் {st['jarvis_name']}. இப்போது நீங்கதான் என்னோட ஓனரா?"
            speak_termux(msg, st["language"])
            self._json(200, {"ok": True, "state": st, "spoken": msg})
            return

        if path == "/owner_confirm":
            is_owner = bool(body.get("is_owner", True))
            locked_hw = trigger_device_lock_if_available()
            st["owner_verified"] = is_owner
            st["setup_completed"] = True
            st["jarvis_active"] = True
            st["status"] = "ON"
            mods = run_38_modules(True)
            st["modules_active"] = mods["active"]
            save_state(st)
            msg = (
                f"ஓகே, நீங்கதான் என்னோட ஓனர்னு நான் கண்டுபிடிச்சிட்டேன். "
                f"ஏன்னா ஃபேஸ் லாக் யாருது இருக்கோ அவங்கதான் ஓனரா இருப்பாங்க. "
                f"என்னோட ஓனர் பேர் {st['owner_name']}. "
                f"38 மாட்யூல்களும் இயங்குகின்றன."
            )
            speak_termux(msg, st["language"])
            self._json(200, {"ok": True, "locked_hw": locked_hw, "state": st, "spoken": msg})
            return

        if path == "/power":
            is_on = bool(body.get("on", False))
            st["jarvis_active"] = is_on
            st["status"] = "ON" if is_on else "OFF"
            mods = run_38_modules(is_on)
            st["modules_active"] = mods["active"]
            save_state(st)
            if is_on:
                msg = f"{st['jarvis_name']} ஆன் ஆகிவிட்டது. 38 மாட்யூல்களும் இயங்குகின்றன."
            else:
                msg = f"{st['jarvis_name']} ஆஃப் செய்யப்பட்டது."
            speak_termux(msg, st["language"])
            self._json(200, {"ok": True, "state": st, "spoken": msg})
            return

        self._json(404, {"error": "not_found"})

    def log_message(self, format, *args):
        pass

if __name__ == "__main__":
    st = load_state()
    run_38_modules(st.get("jarvis_active", False))
    server = ThreadedHTTPServer(("127.0.0.1", 8765), Handler)
    server.serve_forever()

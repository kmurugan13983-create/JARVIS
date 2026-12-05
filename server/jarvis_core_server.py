import json, os, time, subprocess
from http.server import HTTPServer, BaseHTTPRequestHandler
from socketserver import ThreadingMixIn

class ThreadedHTTPServer(ThreadingMixIn, HTTPServer):
    daemon_threads = True

BASE_DIR = os.path.expanduser("~/JARVIS")
DATA_DIR = os.path.join(BASE_DIR, "data")
DIST_DIR = os.path.join(BASE_DIR, "dist")
STATE_FILE = os.path.join(DATA_DIR, "jarvis_state.json")
HTML_FILE = os.path.join(DIST_DIR, "JARVIS_AI_APP.html")

DEFAULT_STATE = {
    "jarvis_active": False,
    "status": "OFF",
    "setup_done": False,
    "jarvis_name": "JARVIS",
    "owner_name": "",
    "voice_mode": "male-ta",
    "face_verified": False,
    "voice_assistant": False,
    "voice_control": False,
    "updated_at": int(time.time())
}

def load_state():
    os.makedirs(DATA_DIR, exist_ok=True)
    if not os.path.exists(STATE_FILE):
        with open(STATE_FILE, "w", encoding="utf-8") as f:
            json.dump(dict(DEFAULT_STATE), f, indent=2, ensure_ascii=False)
        return dict(DEFAULT_STATE)
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        d = json.load(f)
    for k, v in DEFAULT_STATE.items():
        d.setdefault(k, v)
    return d

def save_state(st):
    os.makedirs(DATA_DIR, exist_ok=True)
    st["updated_at"] = int(time.time())
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(st, f, indent=2, ensure_ascii=False)
    return st

def speak_jarvis(text: str, lang: str = "ta-IN"):
    st = load_state()
    if not st.get("jarvis_active") or not text:
        return
    try:
        subprocess.Popen(["termux-tts-speak", "-l", lang, text], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass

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
        p = self.path.split("?")[0]
        if p in ("/", "/app", "/index.html"):
            with open(HTML_FILE, "rb") as f:
                data = f.read()
            self.send_response(200)
            self._cors()
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if p == "/status":
            self._json(200, load_state())
            return
        self._json(404, {"error": "not_found"})

    def do_POST(self):
        p = self.path.split("?")[0]
        ln = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(ln).decode("utf-8") if ln else "{}"
        try:
            body = json.loads(raw)
        except Exception:
            body = {}

        st = load_state()

        if p == "/setup":
            if body.get("jarvis_name"):
                st["jarvis_name"] = str(body["jarvis_name"]).strip()
            if body.get("owner_name"):
                st["owner_name"] = str(body["owner_name"]).strip()
            if body.get("voice_mode"):
                st["voice_mode"] = str(body["voice_mode"]).strip()
            if body.get("face_verified") is not None:
                st["face_verified"] = bool(body["face_verified"])
            if body.get("setup_done") is not None:
                st["setup_done"] = bool(body["setup_done"])
            st["jarvis_active"] = True
            st["status"] = "ON"
            st["voice_assistant"] = True
            st["voice_control"] = True
            save_state(st)
            msg = f"வணக்கம் {st['owner_name'] or 'ஓனர்'}. {st['jarvis_name']} வாய்ஸ் அசிஸ்டன்ட் மற்றும் வாய்ஸ் கண்ட்ரோல் இயங்குகிறது."
            speak_jarvis(msg)
            self._json(200, {"ok": True, "state": st, "spoken": msg})
            return

        if p == "/power":
            is_on = bool(body.get("on", False))
            st["jarvis_active"] = is_on
            st["status"] = "ON" if is_on else "OFF"
            st["voice_assistant"] = is_on
            st["voice_control"] = is_on
            save_state(st)
            if is_on:
                msg = f"{st['jarvis_name']} ஆன் ஆகிவிட்டது."
                speak_jarvis(msg)
            else:
                msg = ""
            self._json(200, {"ok": True, "state": st, "spoken": msg})
            return

        self._json(404, {"error": "not_found"})

    def log_message(self, format, *args):
        pass

if __name__ == "__main__":
    load_state()
    ThreadedHTTPServer(("127.0.0.1", 8766), Handler).serve_forever()

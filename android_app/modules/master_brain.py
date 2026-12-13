
import os
import json
import subprocess
import py_compile
import urllib.request
import urllib.error
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get("JARVIS_DATA_DIR", str(ROOT / "data"))) / "master_brain"

def _read_key(provider):
    if provider == "gemini":
        candidates = [
            os.environ.get("GEMINI_API_KEY", ""),
            str(Path.home() / ".config/jarvis/gemini_key"),
            str(Path.home() / ".gemini_api_key"),
        ]
    else:
        candidates = [
            os.environ.get("OPENROUTER_API_KEY", ""),
            str(Path.home() / ".jarvis_key"),
        ]

    for item in candidates:
        if not item:
            continue
        if len(item) > 100 and not os.path.isfile(item):
            return item.strip()
        try:
            value = Path(item).read_text(encoding="utf-8").strip()
            if value:
                return value
        except (OSError, UnicodeError):
            pass
    return ""

def save(name, value):
    DATA.mkdir(parents=True, exist_ok=True)
    path = DATA / (name + ".json")
    try:
        old = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(old, list):
            old = [old]
    except (OSError, ValueError, TypeError):
        old = []
    old.append(value)
    temp = path.with_suffix(".json.tmp")
    temp.write_text(
        json.dumps(old, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    temp.replace(path)
    return True

def _module_exists(module):
    for base in (ROOT / "modules", ROOT / "android_app" / "modules"):
        if (base / (module + ".py")).is_file():
            return True
    return False

def command_router(command):
    c = str(command or "").strip().lower()
    routes = [
        (("game", "gaming", "play", "விளையாட்டு"), "auto_gaming"),
        (("voice", "speak", "பேசு", "குரல்"), "voice_control"),
        (("memory", "remember", "நினைவகம்"), "knowledge_brain"),
        (("phone", "call", "mobile", "தொலைபேசி"), "phone_tracker"),
        (("error", "bug", "பிழை"), "master_brain"),
    ]
    for words, module in routes:
        if any(word in c for word in words):
            return module if _module_exists(module) else "master_voice_center"
    return "master_voice_center"

def ai_multi_brain(prompt, provider="gemini"):
    prompt = str(prompt or "").strip()
    provider = str(provider or "gemini").strip().lower()
    if not prompt:
        return {"status": "INVALID_INPUT", "message": "Prompt is empty."}

    if provider not in ("gemini", "openrouter"):
        return {"status": "UNSUPPORTED_PROVIDER", "provider": provider}

    key = _read_key(provider)
    if not key:
        return {
            "status": "NOT_CONFIGURED",
            "provider": provider,
            "message": "API key not found. Add the key securely before using this provider."
        }

    try:
        if provider == "gemini":
            model = os.environ.get("JARVIS_GEMINI_MODEL", "gemini-3.5-flash-lite")
            url = (
                "https://generativelanguage.googleapis.com/v1beta/models/"
                + model + ":generateContent?key=" + key
            )
            payload = {
                "contents": [{"parts": [{"text": prompt}]}]
            }
            headers = {"Content-Type": "application/json"}
        else:
            model = os.environ.get("OPENROUTER_MODEL", "openrouter/free")
            url = "https://openrouter.ai/api/v1/chat/completions"
            payload = {
                "model": model,
                "messages": [{"role": "user", "content": prompt}]
            }
            headers = {
                "Content-Type": "application/json",
                "Authorization": "Bearer " + key
            }

        request = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST"
        )
        with urllib.request.urlopen(request, timeout=45) as response:
            result = json.loads(response.read().decode("utf-8"))

        if provider == "gemini":
            answer = result["candidates"][0]["content"]["parts"][0]["text"]
        else:
            answer = result["choices"][0]["message"]["content"]

        return {
            "status": "SUCCESS",
            "provider": provider,
            "model": model,
            "response": answer
        }
    except urllib.error.HTTPError as e:
        detail = ""
        try:
            detail = e.read().decode("utf-8", errors="replace")[:1200]
        except Exception:
            pass
        return {
            "status": "API_ERROR",
            "provider": provider,
            "http_code": e.code,
            "message": detail or str(e)
        }
    except Exception as e:
        return {
            "status": "CONNECTION_ERROR",
            "provider": provider,
            "message": str(e)
        }

def smart_app_launcher(package):
    package = str(package or "").strip()
    if not package:
        return "Launch failed: package name is empty."
    try:
        subprocess.Popen(
            ["monkey", "-p", package, "1"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        return "Launch command sent: " + package
    except Exception as e:
        return "Launch failed: " + str(e)

def automatic_error_detector():
    errors = []
    excluded = {
        ".git", "__pycache__", ".venv", "venv",
        "backup", "backups", "archive_backups",
        "dist", "build", "p4a-check", ".buildozer"
    }
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [
            d for d in dirs
            if d not in excluded and not d.startswith("backup_")
        ]
        for name in files:
            if not name.endswith(".py"):
                continue
            path = Path(base) / name
            try:
                py_compile.compile(str(path), doraise=True)
            except Exception as e:
                errors.append({
                    "file": str(path.relative_to(ROOT)),
                    "error": str(e)
                })
    return errors

def build_failure_analyzer(log_text):
    lines = str(log_text or "").splitlines()
    patterns = (
        "build failed", "failed", "failure", "error:",
        "exception", "traceback", "could not", "cannot",
        "not found", "permission denied", "unsupported",
        "compilation failed", "gradle task", "sdk location",
        "no matching", "timed out"
    )
    found = []
    seen = set()
    for line in lines:
        clean = line.strip()
        low = clean.lower()
        if clean and any(word in low for word in patterns):
            if clean not in seen:
                found.append(clean[:1000])
                seen.add(clean)
    return found

def self_learning_knowledge_base(topic, information=""):
    topic = str(topic or "").strip()
    information = str(information or "").strip()
    if not topic:
        return "Knowledge not saved: topic is empty."
    save("jarvis_knowledge", {
        "topic": topic,
        "information": information,
    })
    return "Knowledge saved."

def master_voice_command_center(command):
    module = command_router(command)
    return {
        "command": str(command or ""),
        "selected_module": module,
        "module_available": _module_exists(module),
        "status": "ROUTE_READY" if _module_exists(module) else "FALLBACK"
    }


def execute_voice_command(command):
    """
    Safe voice entry point.
    Routes through the master brain and uses the existing
    JARVIS chat engine as a controlled fallback.
    """
    command = str(command or "").strip()

    if not command:
        return {
            "status": "INVALID_INPUT",
            "message": "கட்டளை கிடைக்கவில்லை."
        }

    route = master_voice_command_center(command)

    try:
        from jarvis import chat
        answer = chat(command)

        return {
            "status": "FALLBACK_EXECUTED",
            "route": route,
            "execution_status": "EXECUTED",
            "answer": str(answer)
        }

    except Exception as exc:
        return {
            "status": "EXECUTION_ERROR",
            "route": route,
            "execution_status": "FAILED",
            "error": str(exc)[:250]
        }

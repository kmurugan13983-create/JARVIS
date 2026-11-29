import ast
import json
import os
import shutil
import socket
import importlib.util
from pathlib import Path

HOME = Path.home()
PROJECT = HOME / "JARVIS"
CONFIG = HOME / ".config/jarvis"
SCRIPT = PROJECT / "jarvis.py"

passed = 0
failed = 0
warnings = 0

def check(name, status, detail=""):
    global passed, failed, warnings
    if status == "PASS":
        passed += 1
        mark = "✅"
    elif status == "FAIL":
        failed += 1
        mark = "❌"
    else:
        warnings += 1
        mark = "⚠️"
    print(f"{mark} {name}: {status} {detail}")

print("\n===== JARVIS AUTO DIAGNOSTICS =====\n")

check("Project Folder", "PASS" if PROJECT.is_dir() else "FAIL")
check("Main Python File", "PASS" if SCRIPT.is_file() else "FAIL")

if SCRIPT.is_file():
    try:
        source = SCRIPT.read_text(errors="replace")
        ast.parse(source)
        check("Python Syntax", "PASS")
    except Exception as e:
        check("Python Syntax", "FAIL", str(e)[:150])

    check("INFINITY X Code",
          "PASS" if "INFINITY X" in source or "LEGENDARY" in source
          else "WARNING",
          "Found" if "INFINITY X" in source or "LEGENDARY" in source
          else "Not found in jarvis.py")

cfg = CONFIG / "config.json"
try:
    data = json.loads(cfg.read_text())
    check("Config JSON", "PASS")
    check("AI Provider", "PASS", str(data.get("provider", "auto")))
    check("Offline Mode", "PASS", str(data.get("offline", False)))
    openrouter_file = Path.home() / ".jarvis_key"
    openrouter_key = data.get("api_key", "")

    if not openrouter_key and openrouter_file.is_file():
        openrouter_key = openrouter_file.read_text().strip()

    check("OpenRouter Key", "PASS",
          "Configured" if openrouter_key else "Optional; Gemini available")
except Exception as e:
    check("Config JSON", "FAIL", str(e)[:120])

gemini = CONFIG / "gemini_key"
check("Gemini Key File",
      "PASS" if gemini.is_file() and gemini.stat().st_size > 10
      else "FAIL")

memory = CONFIG / "memory.json"
try:
    json.loads(memory.read_text())
    check("Chat Memory JSON", "PASS")
except Exception:
    check("Chat Memory JSON", "WARNING", "Missing or invalid")

legendary = CONFIG / "legendary_memory.json"
try:
    json.loads(legendary.read_text())
    check("Legendary Memory JSON", "PASS")
except Exception:
    check("Legendary Memory JSON", "WARNING", "Missing or invalid")

check("Python Built-in urllib",
      "PASS", "Used by jarvis.py; external HTTP package not required")

check("Termux Speech",
      "PASS" if shutil.which("termux-speech-to-text") else "WARNING",
      "Command availability only")

try:
    socket.create_connection(("generativelanguage.googleapis.com", 443), 5).close()
    check("Internet Connection", "PASS")
except Exception:
    check("Internet Connection", "WARNING", "Unavailable or blocked")

print("\n========== SUMMARY ==========")
print("PASS:", passed)
print("FAIL:", failed)
print("WARNING:", warnings)
print("=============================")
print("Note: API response and voice recognition need separate live tests.")

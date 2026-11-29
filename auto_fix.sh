#!/data/data/com.termux/files/usr/bin/bash

echo "===== JARVIS ULTRA AUTO REPAIR ====="

pkg update -y
pkg install python termux-api -y

mkdir -p ~/JARVIS
chmod 700 ~

python - <<'PY'
from pathlib import Path
import getpass

p = Path.home() / ".jarvis_key"
key = getpass.getpass("Paste OpenRouter API Key: ").strip()

if not key.startswith("sk-or-v1-") or len(key) < 30:
    print("ERROR: OpenRouter API Key is incorrect.")
    raise SystemExit(1)

p.write_text(key)
p.chmod(0o600)
print("API KEY SAVED SUCCESSFULLY")
PY

if [ $? -ne 0 ]; then
    echo "SETUP STOPPED: API KEY REQUIRED"
    exit 1
fi

python - <<'PY'
import json
import pathlib
import urllib.request

key = (pathlib.Path.home()/".jarvis_key").read_text().strip()
url = "https://openrouter.ai/api/v1/models"
req = urllib.request.Request(url, headers={"Authorization":"Bearer "+key})

try:
    with urllib.request.urlopen(req, timeout=30) as r:
        print("OPENROUTER:", r.status)
        print("JARVIS AI CONNECTION READY")
except Exception as e:
    print("AI CONNECTION ERROR:", e)
PY

echo "===== JARVIS REPAIR FINISHED ====="

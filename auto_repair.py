from pathlib import Path
import re
import json
import urllib.request
import urllib.error

home = Path.home()
keyfile = home / ".jarvis_key"

print("\n===== JARVIS AUTO REPAIR =====")

# 1. Find API key
key = ""
if keyfile.exists():
    key = keyfile.read_text().strip()

# 2. Try existing config
config = home / ".config/jarvis/config.json"
if not key and config.exists():
    try:
        data = json.loads(config.read_text())
        key = data.get("api_key", "")
    except Exception:
        pass

# 3. Validate key format
if not re.fullmatch(r"sk-or-v1-[0-9a-f]{64}", key):
    print("REPAIR REQUIRED: API KEY NOT VALID")
    print("OpenRouter key must be copied correctly.")
    print("No fake validation will be performed.")
    raise SystemExit(1)

# 4. Secure key storage
keyfile.write_text(key)
keyfile.chmod(0o600)

# 5. Real API authentication test
req = urllib.request.Request(
    "https://openrouter.ai/api/v1/models",
    headers={"Authorization": "Bearer " + key}
)

try:
    with urllib.request.urlopen(req, timeout=20) as response:
        print("API CONNECTION:", response.status)
        print("JARVIS API STATUS: CONNECTED")
except urllib.error.HTTPError as e:
    print("API HTTP ERROR:", e.code)
    print("Check API key status and account.")
except Exception as e:
    print("CONNECTION ERROR:", type(e).__name__)

print("===== REPAIR TEST FINISHED =====")

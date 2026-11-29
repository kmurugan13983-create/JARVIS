from pathlib import Path
import getpass
import urllib.request
import urllib.error
import json

print("\n===== JARVIS API KEY REPAIR =====")

key = getpass.getpass("Enter NEW OpenRouter API Key: ").strip()

if not key.startswith("sk-or-v1-"):
    print("ERROR: Invalid OpenRouter key format")
    raise SystemExit(1)

if len(key) != 73:
    print("WARNING: Key length differs from expected format")

# Save new key securely
key_file = Path.home() / ".jarvis_key"
key_file.write_text(key + "\n")
key_file.chmod(0o600)

print("KEY SAVED: PASS")

# Test API connection
url = "https://openrouter.ai/api/v1/models"

req = urllib.request.Request(
    url,
    headers={"Authorization": "Bearer " + key}
)

try:
    with urllib.request.urlopen(req, timeout=20) as response:
        print("API CONNECTION:", response.status)
        print("JARVIS API STATUS: PASS")

except urllib.error.HTTPError as e:
    print("API CONNECTION:", e.code)
    print("ERROR:", e.read().decode()[:500])
    print("JARVIS API STATUS: FAIL")

except Exception as e:
    print("CONNECTION ERROR:", str(e))

print("===== REPAIR FINISHED =====")

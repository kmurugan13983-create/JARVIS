#!/data/data/com.termux/files/usr/bin/bash

echo "===== JARVIS ULTRA AI SETUP ====="

read -r -p "Paste FULL OpenRouter API Key: " KEY

if [ ${#KEY} -lt 20 ]; then
    echo "ERROR: API KEY EMPTY OR TOO SHORT"
    exit 1
fi

if [[ "$KEY" != sk-or-* ]]; then
    echo "ERROR: This does not look like an OpenRouter key."
    exit 1
fi

printf '%s' "$KEY" > ~/.jarvis_key
chmod 600 ~/.jarvis_key
unset KEY

cat > check_key.py <<'PY'
import json
import pathlib
import urllib.request
import urllib.error

key = pathlib.Path.home().joinpath(".jarvis_key").read_text().strip()

if not key:
    print("ERROR: API KEY EMPTY")
    raise SystemExit(1)

data = {
    "model": "openrouter/free",
    "messages": [
        {"role": "user", "content": "Reply only: JARVIS ONLINE"}
    ]
}

req = urllib.request.Request(
    "https://openrouter.ai/api/v1/chat/completions",
    data=json.dumps(data).encode(),
    headers={
        "Authorization": "Bearer " + key,
        "Content-Type": "application/json",
        "HTTP-Referer": "https://openrouter.ai",
        "X-Title": "JARVIS Ultra"
    },
    method="POST"
)

try:
    with urllib.request.urlopen(req, timeout=45) as r:
        result = json.loads(r.read().decode())
        print("\nSUCCESS:", r.status)
        print("JARVIS AI:", result["choices"][0]["message"]["content"])
except urllib.error.HTTPError as e:
    print("\nHTTP ERROR:", e.code)
    print(e.read().decode()[:1500])
except Exception as e:
    print("\nERROR:", str(e))
PY

echo "===== TESTING OPENROUTER ====="
python check_key.py

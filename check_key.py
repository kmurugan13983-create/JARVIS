import json
import pathlib
import urllib.request
import urllib.error

key = pathlib.Path.home().joinpath(".jarvis_key").read_text().strip()

print("KEY LENGTH:", len(key))
print("KEY PREFIX:", key[:8])
print("KEY FORMAT:", key.startswith("sk-or-v1-"))

if not key.startswith("sk-or-v1-"):
    print("ERROR: Invalid OpenRouter key format")
    raise SystemExit(1)

data = {
    "model": "openrouter/free",
    "messages": [
        {"role": "user", "content": "Reply only JARVIS ONLINE"}
    ]
}

headers = {
    "Authorization": "Bearer " + key,
    "Content-Type": "application/json",
    "HTTP-Referer": "https://openrouter.ai",
    "X-Title": "JARVIS Ultra"
}

req = urllib.request.Request(
    "https://openrouter.ai/api/v1/chat/completions",
    data=json.dumps(data).encode("utf-8"),
    headers=headers,
    method="POST"
)

print("AUTH HEADER CREATED:", bool(req.get_header("Authorization")))

try:
    with urllib.request.urlopen(req, timeout=45) as response:
        result = json.loads(response.read().decode())
        print("SUCCESS:", response.status)
        print("JARVIS AI:", result["choices"][0]["message"]["content"])

except urllib.error.HTTPError as e:
    print("HTTP ERROR:", e.code)
    print(e.read().decode()[:1000])

except Exception as e:
    print("ERROR:", str(e))

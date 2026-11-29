import json
import urllib.request

key = open("/data/data/com.termux/files/home/.jarvis_key").read().strip()

data = json.dumps({
    "model": "openrouter/free",
    "messages": [
        {"role": "user", "content": "வணக்கம் JARVIS"}
    ]
}).encode()

req = urllib.request.Request(
    "https://openrouter.ai/api/v1/chat/completions",
    data=data,
    headers={
        "Authorization": "Bearer " + key,
        "Content-Type": "application/json"
    }
)

try:
    with urllib.request.urlopen(req, timeout=60) as r:
        result = json.loads(r.read())
        print(result["choices"][0]["message"]["content"])
except Exception as e:
    print("ERROR:", e)

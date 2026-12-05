import os, time, urllib.request, urllib.error, http.client, json

run_id = "46506574473"
token_path = os.path.expanduser("~/JARVIS/data/.gh_token")
with open(token_path) as f:
    token = f.read().strip()

url = f"https://api.github.com/repos/kmurugan13983-create/JARVIS/actions/runs/{run_id}"
headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json",
    "User-Agent": "JARVIS-Termux-Poller",
}

while True:
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
        data = json.loads(raw)
        status = data.get("status")
        conclusion = data.get("conclusion")
        print(f"RUN {run_id} -> status: {status} | conclusion: {conclusion}", flush=True)
        if status == "completed":
            print("கம்ப்ளீட் வந்துருச்சு!", flush=True)
            break
    except (TimeoutError, urllib.error.URLError, http.client.HTTPException, json.JSONDecodeError, OSError) as e:
        print(f"Light retry ({type(e).__name__})...", flush=True)
    time.sleep(20)

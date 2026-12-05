import io, json, os, re, urllib.request, zipfile

REPO = "kmurugan13983-create/JARVIS"
RUN_ID = "46572570443"
TOKEN = os.environ.get("GITHUB_TOKEN", "")

def fetch(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()

st, jraw = fetch(f"https://api.github.com/repos/{REPO}/actions/runs/{RUN_ID}/jobs")
if st == 200:
    jdata = json.loads(jraw.decode("utf-8", errors="replace") or "{}")
    for j in jdata.get("jobs") or []:
        print("JOB:", j.get("name"), "->", j.get("conclusion"))
        for s in j.get("steps") or []:
            print(f"  [{s.get('number')}] {s.get('name')}: {s.get('conclusion')}")

lst, lraw = fetch(f"https://api.github.com/repos/{REPO}/actions/runs/{RUN_ID}/logs")
print("LOGS_HTTP:", lst, "BYTES:", len(lraw))
assert lst == 200 and lraw, f"Failed to fetch logs: HTTP {lst}"

with open(f"run_{RUN_ID}_logs.zip", "wb") as f:
    f.write(lraw)

with zipfile.ZipFile(io.BytesIO(lraw)) as zf:
    build_names = [n for n in zf.namelist() if "build android apk" in n.lower() or n.endswith("6_Build Android APK.txt")]
    target = build_names[0] if build_names else next((n for n in zf.namelist() if "build" in n.lower()), None)
    print("Log file:", target)
    lines = zf.read(target).decode("utf-8", errors="replace").splitlines()
    print("Total lines:", len(lines))

    # Show lines right before the final ENVIRONMENT dump
    env_idx = next((i for i, ln in enumerate(lines) if "# ENVIRONMENT:" in ln), len(lines))
    start = max(0, env_idx - 45)
    for j in range(start, min(len(lines), env_idx + 5)):
        print(f"{j + 1}: {lines[j][:220]}")

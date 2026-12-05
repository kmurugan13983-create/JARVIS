import os, urllib.request, zipfile, io, re

token_path = os.path.expanduser("~/JARVIS/data/.gh_token")
with open(token_path) as f:
    token = f.read().strip()

headers = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
logs_url = "https://api.github.com/repos/kmurugan13983-create/JARVIS/actions/runs/46506574473/logs"

with urllib.request.urlopen(urllib.request.Request(logs_url, headers=headers), timeout=30) as r:
    zf = zipfile.ZipFile(io.BytesIO(r.read()))

for name in zf.namelist():
    if "Build Android APK" in name or name.endswith("0_build.txt"):
        lines = zf.read(name).decode("utf-8", errors="replace").splitlines()
        hits = [l for l in lines if re.search(r"(error:|failed|exception|traceback|not found|exit code)", l, re.I)]
        print(f"=== {name} (lines={len(lines)}, hits={len(hits)}) ===")
        for l in hits[-25:]:
            print(l)
        print("--- LAST 15 ---")
        for l in lines[-15:]:
            print(l)

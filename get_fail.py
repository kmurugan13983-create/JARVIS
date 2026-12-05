import os, urllib.request, zipfile, io, re

token = open(os.path.expanduser("~/JARVIS/data/.gh_token")).read().strip()
url = "https://api.github.com/repos/kmurugan13983-create/JARVIS/actions/runs/46506574473/logs"
req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
zf = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(req, timeout=30).read()))

for name in zf.namelist():
    if "Build Android APK" in name:
        lines = zf.read(name).decode("utf-8", errors="replace").splitlines()
        hits = [x for x in lines if re.search(r"error:|failed|exception|traceback|command failed|exit code", x, re.I)]
        print("LOG:", name, "| LINES:", len(lines), "| HITS:", len(hits))
        for x in hits[-15:]:
            print("HIT:", x)
        print("--- TAIL ---")
        for x in lines[-15:]:
            print("TAIL:", x)

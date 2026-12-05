import os, urllib.request, zipfile, io

t = open(os.path.expanduser("~/JARVIS/data/.gh_token")).read().strip()
u = "https://api.github.com/repos/kmurugan13983-create/JARVIS/actions/runs/46506574473/logs"
zf = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers={"Authorization": f"Bearer {t}", "Accept": "application/vnd.github+json"}), timeout=30).read()))

for n in zf.namelist():
    if "Build Android APK" in n:
        for line in zf.read(n).decode("utf-8", errors="replace").splitlines()[-20:]:
            print(line)

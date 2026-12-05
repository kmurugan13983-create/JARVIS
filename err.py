import os, urllib.request, zipfile, io
u = "https://api.github.com/repos/kmurugan13983-create/JARVIS/actions/runs/46506574473/logs"
h = {"Authorization": "Bearer " + open(os.path.expanduser("~/JARVIS/data/.gh_token")).read().strip(), "Accept": "application/vnd.github+json"}
z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=30).read()))
[print("\n".join(z.read(n).decode(errors="replace").splitlines()[-15:])) for n in z.namelist() if "Build Android APK" in n]

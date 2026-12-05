import io
import json
import os
import urllib.request
import zipfile

token = open(os.path.expanduser("~/JARVIS/data/.gh_token")).read().strip()
h = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json",
}

jobs_url = "https://api.github.com/repos/kmurugan13983-create/JARVIS/actions/runs/46565578553/jobs"
js = json.loads(urllib.request.urlopen(urllib.request.Request(jobs_url, headers=h), timeout=20).read()).get("jobs", [])

for j in js:
    print("JOB:", j.get("name"), "| CONCLUSION:", j.get("conclusion"))
    for s in j.get("steps", []):
        if s.get("conclusion") not in (None, "success"):
            print(f"  - {s.get('name')}: {s.get('conclusion')}")

logs_url = "https://api.github.com/repos/kmurugan13983-create/JARVIS/actions/runs/46565578553/logs"
raw_zip = urllib.request.urlopen(urllib.request.Request(logs_url, headers=h), timeout=30).read()
z = zipfile.ZipFile(io.BytesIO(raw_zip))

lines = []
for name in z.namelist():
    chunk = z.read(name).decode("utf-8", "replace").splitlines()
    lines.extend(chunk[-50:])

print("\n--- TAIL LOGS ---")
print("\n".join(lines[-90:]))

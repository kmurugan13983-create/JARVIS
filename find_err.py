import io
import json
import os
import re
import urllib.request
import zipfile

token = open(os.path.expanduser("~/JARVIS/data/.gh_token")).read().strip()
h = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json",
}

logs_url = "https://api.github.com/repos/kmurugan13983-create/JARVIS/actions/runs/46565578553/logs"
raw_zip = urllib.request.urlopen(urllib.request.Request(logs_url, headers=h), timeout=30).read()
z = zipfile.ZipFile(io.BytesIO(raw_zip))

pat = re.compile(r"(error:|error\b|exception|traceback|failed|no such file|not found|permission denied)", re.I)

for name in z.namelist():
    lines = z.read(name).decode("utf-8", "replace").splitlines()
    hits = [ln for ln in lines if pat.search(ln)]
    if hits:
        print(f"=== {name} (hits: {len(hits)}) ===")
        for ln in hits[-35:]:
            print(ln)

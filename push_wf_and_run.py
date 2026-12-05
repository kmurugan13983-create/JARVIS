import base64
import json
import os
import time
import urllib.error
import urllib.request

repo = "kmurugan13983-create/JARVIS"
wf_path = ".github/workflows/build_apk.yml"
token_file = os.path.expanduser("~/JARVIS/data/.gh_token")

with open(token_file, "r", encoding="utf-8") as f:
    token = f.read().strip()

if not token:
    raise RuntimeError("Token empty in ~/JARVIS/data/.gh_token")

headers = {
    "Authorization": f"Bearer {token}",
    "Accept": "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
    "Content-Type": "application/json",
}

wf_content = """name: Build APK

on:
  workflow_dispatch: {}

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.11'

      - name: Install system dependencies for Buildozer
        run: |
          sudo apt-get update
          sudo apt-get install -y \\
            git zip unzip openjdk-17-jdk autoconf libtool libltdl-dev pkg-config \\
            zlib1g-dev libncurses-dev cmake libffi-dev libssl-dev

      - name: Install Buildozer and Cython
        run: |
          python -m pip install "pip==24.3.1"
          pip install buildozer cython==0.29.36 virtualenv "setuptools<81" wheel

      - name: Build Android APK
        run: |
          buildozer android debug

      - name: Upload APK Artifact
        uses: actions/upload-artifact@v4
        with:
          name: jarvis-apk
          path: bin/*.apk
          if-no-files-found: error
"""

def api_req(method, url, payload=None):
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8", "replace")
            return resp.status, json.loads(raw) if raw.strip() else {}
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        raise RuntimeError(f"HTTP {e.code} on {method} {url}: {body}")

# 1. Get existing file SHA if present
contents_url = f"https://api.github.com/repos/{repo}/contents/{wf_path}"
sha = None
try:
    _, existing = api_req("GET", f"{contents_url}?ref=main")
    sha = existing.get("sha")
except RuntimeError as e:
    if "HTTP 404" not in str(e):
        raise

# 2. Update workflow file via GitHub Contents API
put_payload = {
    "message": "Fix pip<25 compatibility in build_apk workflow",
    "content": base64.b64encode(wf_content.encode("utf-8")).decode("ascii"),
    "branch": "main",
}
if sha:
    put_payload["sha"] = sha

api_req("PUT", contents_url, put_payload)
print("OK: Updated .github/workflows/build_apk.yml on GitHub main")

# 3. Trigger workflow_dispatch
dispatch_url = f"https://api.github.com/repos/{repo}/actions/workflows/build_apk.yml/dispatches"
api_req("POST", dispatch_url, {"ref": "main"})
print("OK: Dispatched build_apk.yml workflow")

# 4. Find the newly started run ID
time.sleep(3)
runs_url = f"https://api.github.com/repos/{repo}/actions/runs?event=workflow_dispatch&per_page=5"
_, runs_data = api_req("GET", runs_url)
runs = runs_data.get("workflow_runs", [])
if runs:
    top = runs[0]
    print(f"NEW_RUN_ID: {top.get('id')} | STATUS: {top.get('status')} | URL: {top.get('html_url')}")
else:
    print("Dispatched, run list pending.")

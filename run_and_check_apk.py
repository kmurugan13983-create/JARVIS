import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request

REPO = "kmurugan13983-create/JARVIS"
BRANCH = "main"
WORKFLOW_PATH = ".github/workflows/build_apk.yml"
LOCAL_WF = os.path.expanduser(f"~/JARVIS/{WORKFLOW_PATH}")
TOKEN_FILE = os.path.expanduser("~/JARVIS/data/.gh_token")
LAST_RUN_FILE = os.path.expanduser("~/JARVIS/data/.last_run_id")


def get_token() -> str:
    env_tok = os.environ.get("GITHUB_TOKEN", "").strip()
    if env_tok:
        return env_tok
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, "r", encoding="utf-8") as f:
            tok = f.read().strip()
            if tok:
                return tok
    print("ERROR: GitHub token not found.")
    sys.exit(1)


def api_req(method: str, url: str, token: str, payload: dict | None = None):
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "JARVIS-APK-Runner",
    }
    data = None
    if payload is not None:
        headers["Content-Type"] = "application/json"
        data = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return resp.status, json.loads(raw) if raw.strip() else {}
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        print(f"HTTP_ERROR {e.code} on {method} {url}: {err_body}")
        return e.code, {}
    except Exception as e:
        print(f"REQ_ERROR on {method} {url}: {e}")
        return 0, {}


def main():
    if not os.path.exists(LOCAL_WF):
        print(f"ERROR: Local workflow file not found: {LOCAL_WF}")
        sys.exit(1)

    with open(LOCAL_WF, "rb") as f:
        content_b64 = base64.b64encode(f.read()).decode("ascii")

    token = get_token()
    contents_url = f"https://api.github.com/repos/{REPO}/contents/{WORKFLOW_PATH}"

    status, existing = api_req("GET", f"{contents_url}?ref={BRANCH}", token)
    sha = existing.get("sha") if status == 200 and isinstance(existing, dict) else None

    put_payload = {
        "message": "Update build_apk.yml via JARVIS",
        "content": content_b64,
        "branch": BRANCH,
    }
    if sha:
        put_payload["sha"] = sha

    put_status, _ = api_req("PUT", contents_url, token, put_payload)
    if put_status in (200, 201):
        print(f"OK: Updated {WORKFLOW_PATH} on {BRANCH}")
    else:
        print(f"WARN: Update status {put_status}; proceeding to dispatch.")

    dispatch_url = (
        f"https://api.github.com/repos/{REPO}/actions/workflows/build_apk.yml/dispatches"
    )
    disp_status, _ = api_req("POST", dispatch_url, token, {"ref": BRANCH})
    if disp_status in (201, 204):
        print("OK: Dispatched build_apk.yml workflow")
    else:
        print(f"WARN: Dispatch status {disp_status}")

    run_id = None
    run_url = ""
    run_status = "pending"
    runs_url = (
        f"https://api.github.com/repos/{REPO}/actions/runs"
        f"?event=workflow_dispatch&branch={BRANCH}&per_page=5"
    )

    for _ in range(6):
        time.sleep(2)
        r_status, runs_data = api_req("GET", runs_url, token)
        if r_status == 200 and isinstance(runs_data, dict):
            runs = runs_data.get("workflow_runs") or []
            if runs:
                top = runs[0]
                run_id = top.get("id")
                run_status = top.get("status", "unknown")
                run_url = top.get("html_url", "")
                if run_id:
                    break

    if not run_id:
        if os.path.exists(LAST_RUN_FILE):
            with open(LAST_RUN_FILE, "r", encoding="utf-8") as f:
                run_id = f.read().strip() or None
        if not run_id:
            print("Dispatched, run ID not available yet.")
            sys.exit(0)

    os.makedirs(os.path.dirname(LAST_RUN_FILE), exist_ok=True)
    with open(LAST_RUN_FILE, "w", encoding="utf-8") as f:
        f.write(str(run_id))

    print(f"RUN_ID: {run_id} | INITIAL_STATUS: {run_status} | URL: {run_url}")

    run_api = f"https://api.github.com/repos/{REPO}/actions/runs/{run_id}"
    jobs_api = f"https://api.github.com/repos/{REPO}/actions/runs/{run_id}/jobs"
    last_line = ""

    while True:
        st, info = api_req("GET", run_api, token)
        if st != 200 or not isinstance(info, dict):
            print("WARN: Retrying status check...")
            time.sleep(10)
            continue

        cur_status = info.get("status", "unknown")
        conclusion = info.get("conclusion")
        html_url = info.get("html_url", run_url)
        line = f"STATUS: {cur_status} | CONCLUSION: {conclusion} | URL: {html_url}"
        if line != last_line:
            print(line)
            last_line = line

        if cur_status == "completed":
            _, jobs_data = api_req("GET", jobs_api, token)
            jobs = jobs_data.get("jobs") or [] if isinstance(jobs_data, dict) else []
            for job in jobs:
                print(f"JOB [{job.get('name')}]: {job.get('conclusion')}")
                for step in job.get("steps") or []:
                    if step.get("conclusion") in ("failure", "cancelled", "timed_out"):
                        print(f"  FAILED_STEP: {step.get('name')} ({step.get('conclusion')})")
            break

        time.sleep(15)


if __name__ == "__main__":
    main()

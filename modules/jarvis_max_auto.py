import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from modules.build_github_hub import BuildAndGitHubHub


def _ascii_only(val: str) -> str:
    return "".join(ch for ch in (val or "") if 32 <= ord(ch) < 127).strip()


def _slug_only(val: str) -> str:
    cleaned = _ascii_only(val)
    return cleaned if re.fullmatch(r"[A-Za-z0-9._-]+", cleaned) else ""


class JarvisMaxControl:
    def __init__(self, base_dir: str = "~/JARVIS"):
        self.base_dir = Path(os.path.expanduser(base_dir))
        self.apk_dir = self.base_dir / "builds" / "apk"
        self.state_file = self.base_dir / "data" / "jarvis_max_run.json"
        self.apk_dir.mkdir(parents=True, exist_ok=True)
        self.state_file.parent.mkdir(parents=True, exist_ok=True)
        self.hub = BuildAndGitHubHub(base_dir=str(self.base_dir))

    def _save(self, payload: dict) -> dict:
        with open(self.state_file, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)
        return payload

    def _api_json(self, url: str, headers: dict, method: str = "GET", body: dict | None = None) -> tuple[int, dict | list | str]:
        data = json.dumps(body).encode("ascii") if body is not None else None
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                if not raw.strip():
                    return resp.status, {}
                try:
                    return resp.status, json.loads(raw)
                except Exception:
                    return resp.status, raw
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="replace")
            return e.code, err_body
        except Exception as e:
            return 0, str(e)

    def _open_installer(self, apk_path: str) -> bool:
        try:
            subprocess.run(["termux-open", apk_path], check=False, timeout=15)
            return True
        except Exception:
            return False

    def execute_max_auto(
        self,
        workflow_file: str = "build_apk.yml",
        ref: str = "main",
        poll_sec: int = 20,
        timeout_min: int = 60,
        auto_open_installer: bool = True,
    ) -> dict:
        cfg = getattr(self.hub, "config", {}) or {}
        user = _slug_only(cfg.get("github_username", ""))
        repo = _slug_only(cfg.get("github_repo", ""))
        token_env = _slug_only(cfg.get("github_token_env", "GITHUB_TOKEN")) or "GITHUB_TOKEN"
        token = _ascii_only(os.environ.get(token_env, ""))
        wf = _slug_only(workflow_file) or "build_apk.yml"
        branch = _slug_only(ref) or "main"

        if not user or not repo:
            return self._save({"status": "config_error", "detail": "Invalid github_username or github_repo"})
        if not token:
            return self._save({"status": "auth_error", "detail": f"Missing or non-ASCII {token_env}"})

        cfg["github_username"] = user
        cfg["github_repo"] = repo
        cfg["github_token_env"] = token_env
        self.hub.config = cfg

        headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "User-Agent": "JARVIS-Max-Auto",
            "Content-Type": "application/json",
        }

        dispatch_url = f"https://api.github.com/repos/{user}/{repo}/actions/workflows/{wf}/dispatches"
        code, resp_data = self._api_json(dispatch_url, headers, method="POST", body={"ref": branch})
        if code not in (200, 201, 204):
            return self._save({"status": "trigger_failed", "http_code": code, "detail": resp_data})

        q_branch = urllib.parse.quote(branch, safe="")
        runs_url = f"https://api.github.com/repos/{user}/{repo}/actions/runs?branch={q_branch}&per_page=5"
        deadline = time.time() + (timeout_min * 60)
        run_id = None

        while time.time() < deadline:
            rcode, rdata = self._api_json(runs_url, headers, method="GET")
            if rcode == 200 and isinstance(rdata, dict):
                runs = rdata.get("workflow_runs") or []
                if runs:
                    latest = runs[0]
                    run_id = latest.get("id")
                    status = latest.get("status")
                    conclusion = latest.get("conclusion")
                    if status == "completed":
                        if conclusion != "success":
                            return self._save({"status": "build_failed", "run_id": run_id, "conclusion": conclusion})
                        break
            time.sleep(poll_sec)

        if not run_id:
            return self._save({"status": "timeout"})

        art_url = f"https://api.github.com/repos/{user}/{repo}/actions/runs/{run_id}/artifacts"
        acode, adata = self._api_json(art_url, headers, method="GET")
        if acode != 200 or not isinstance(adata, dict):
            return self._save({"status": "artifact_api_error", "run_id": run_id, "http_code": acode, "detail": adata})

        artifacts = adata.get("artifacts") or []
        if not artifacts:
            return self._save({"status": "no_artifact", "run_id": run_id})

        dl_url = _ascii_only(artifacts[0].get("archive_download_url", ""))
        if not dl_url:
            return self._save({"status": "bad_download_url", "run_id": run_id})

        art_name = _slug_only(artifacts[0].get("name", "apk")) or "apk"
        zip_path = self.apk_dir / f"{art_name}_{run_id}.zip"

        try:
            dl_headers = {k: v for k, v in headers.items() if k != "Content-Type"}
            req = urllib.request.Request(dl_url, headers=dl_headers)
            with urllib.request.urlopen(req, timeout=90) as dl_resp, open(zip_path, "wb") as out:
                out.write(dl_resp.read())
        except Exception as e:
            return self._save({"status": "download_failed", "run_id": run_id, "error": str(e)})

        apk_files = []
        try:
            with zipfile.ZipFile(zip_path, "r") as zf:
                zf.extractall(self.apk_dir)
                for member in zf.namelist():
                    if member.endswith(".apk"):
                        apk_files.append(str(self.apk_dir / member))
        except Exception as e:
            return self._save({"status": "extract_failed", "run_id": run_id, "error": str(e)})

        opened = self._open_installer(apk_files[0]) if (auto_open_installer and apk_files) else False
        return self._save({
            "status": "ready_to_install",
            "run_id": run_id,
            "apk_files": apk_files,
            "installer_triggered": opened,
        })


def start_overnight_build() -> dict:
    return JarvisMaxControl().execute_max_auto()


def jarvis_build_apk_auto() -> dict:
    return JarvisMaxControl().execute_max_auto()


if __name__ == "__main__":
    print(json.dumps(JarvisMaxControl().execute_max_auto(), indent=2, ensure_ascii=False))

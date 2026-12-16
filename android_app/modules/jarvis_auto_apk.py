import json
import os
import time
import urllib.request
import zipfile
from pathlib import Path
from modules.build_github_hub import BuildAndGitHubHub


class JarvisAutoApk:
    def __init__(self, base_dir: str = "~/JARVIS"):
        self.base_dir = Path(os.path.expanduser(base_dir))
        self.apk_dir = self.base_dir / "builds" / "apk"
        self.apk_dir.mkdir(parents=True, exist_ok=True)
        self.hub = BuildAndGitHubHub(base_dir=str(self.base_dir))

    def run_auto(self, workflow_file: str = "build_apk.yml", ref: str = "main", poll_sec: int = 20, timeout_min: int = 45) -> dict:
        trig = self.hub.trigger_github_workflow(workflow_file=workflow_file, ref=ref)
        if trig.get("status") != "triggered":
            return trig

        user = self.hub.config.get("github_username", "").strip()
        repo = self.hub.config.get("github_repo", "").strip()
        token = os.environ.get(self.hub.config.get("github_token_env", "GITHUB_TOKEN"), "").strip()
        headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "User-Agent": "JARVIS-Auto-APK",
        }

        runs_url = f"https://api.github.com/repos/{user}/{repo}/actions/runs?branch={ref}"
        deadline = time.time() + (timeout_min * 60)
        run_id = None

        while time.time() < deadline:
            req = urllib.request.Request(runs_url, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as r:
                runs = json.loads(r.read().decode("utf-8")).get("workflow_runs", [])
            if runs:
                run_id = runs[0].get("id")
                st = runs[0].get("status")
                conc = runs[0].get("conclusion")
                if st == "completed":
                    if conc != "success":
                        return {"status": "failed", "run_id": run_id, "conclusion": conc}
                    break
            time.sleep(poll_sec)

        if not run_id:
            return {"status": "timeout"}

        art_url = f"https://api.github.com/repos/{user}/{repo}/actions/runs/{run_id}/artifacts"
        req = urllib.request.Request(art_url, headers=headers)
        with urllib.request.urlopen(req, timeout=15) as r:
            arts = json.loads(r.read().decode("utf-8")).get("artifacts", [])
        if not arts:
            return {"status": "no_artifact", "run_id": run_id}

        dl_url = arts[0].get("archive_download_url")
        zip_path = self.apk_dir / f"{arts[0].get('name', 'apk_artifact')}_{run_id}.zip"
        dl_req = urllib.request.Request(dl_url, headers=headers)
        with urllib.request.urlopen(dl_req, timeout=60) as dl_r, open(zip_path, "wb") as f:
            f.write(dl_r.read())

        apk_files = []
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(self.apk_dir)
            for name in zf.namelist():
                if name.endswith(".apk"):
                    apk_files.append(str(self.apk_dir / name))

        return {
            "status": "ready",
            "run_id": run_id,
            "zip_file": str(zip_path),
            "apk_files": apk_files,
        }


def jarvis_build_apk_auto() -> dict:
    return JarvisAutoApk().run_auto()


if __name__ == "__main__":
    print(json.dumps(jarvis_build_apk_auto(), indent=2, ensure_ascii=False))

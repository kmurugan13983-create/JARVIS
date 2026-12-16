import json
import os
import subprocess
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path


class BuildAndGitHubHub:
    def __init__(self, base_dir: str = "~/JARVIS"):
        self.base_dir = Path(os.path.expanduser(base_dir))
        self.data_dir = self.base_dir / "data"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.config_path = self.data_dir / "build_github_hub.json"
        self.config = self._load_or_init_config()

    def _load_or_init_config(self) -> dict:
        default_config = {
            "build_tool": "buildozer",
            "github_username": "",
            "github_repo": "",
            "github_token_env": "GITHUB_TOKEN",
            "builds": [],
        }
        if not self.config_path.exists():
            self._save_config(default_config)
            return default_config
        try:
            with open(self.config_path, "r", encoding="utf-8") as f:
                loaded = json.load(f)
            if not isinstance(loaded, dict):
                return default_config
            for k, v in default_config.items():
                loaded.setdefault(k, v)
            return loaded
        except (OSError, json.JSONDecodeError):
            return default_config

    def _save_config(self, data: dict) -> None:
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def configure_build_app(self, build_tool: str = "buildozer") -> dict:
        tool = (build_tool or "buildozer").strip()
        self.config["build_tool"] = tool
        self._save_config(self.config)
        return {"status": "ok", "build_tool": tool}

    def configure_github_app(
        self,
        username: str,
        repo: str,
        token_env: str = "GITHUB_TOKEN",
    ) -> dict:
        self.config["github_username"] = (username or "").strip()
        self.config["github_repo"] = (repo or "").strip()
        self.config["github_token_env"] = (token_env or "GITHUB_TOKEN").strip()
        self.config["builds"] = self.config.get("builds", [])
        self._save_config(self.config)
        return {
            "status": "ok",
            "github_username": self.config["github_username"],
            "github_repo": self.config["github_repo"],
            "token_env": self.config["github_token_env"],
        }

    def check_local_build_environment(self) -> dict:
        tool = self.config.get("build_tool", "buildozer")
        cmd = ["which", tool] if os.name != "nt" else ["where", tool]
        try:
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=5)
            available = res.returncode == 0 and bool(res.stdout.strip())
            path_found = res.stdout.strip() if available else ""
        except (OSError, subprocess.SubprocessError):
            available = False
            path_found = ""
        return {
            "build_tool": tool,
            "local_available": available,
            "executable_path": path_found,
        }

    def trigger_github_workflow(
        self,
        workflow_file: str = "build_apk.yml",
        ref: str = "main",
        inputs: dict | None = None,
    ) -> dict:
        username = self.config.get("github_username", "").strip()
        repo = self.config.get("github_repo", "").strip()
        token_env = self.config.get("github_token_env", "GITHUB_TOKEN").strip()
        token = os.environ.get(token_env, "").strip()

        record = {
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "workflow_file": workflow_file,
            "ref": ref,
            "repo": f"{username}/{repo}" if username and repo else "",
        }

        if not username or not repo or not token:
            record["status"] = "skipped_missing_credentials"
            record["reason"] = "github_username, github_repo, or token missing."
            self.config["builds"].append(record)
            self._save_config(self.config)
            return record

        url = (
            f"https://api.github.com/repos/{username}/{repo}"
            f"/actions/workflows/{workflow_file}/dispatches"
        )
        payload = json.dumps({"ref": ref, "inputs": inputs or {}}).encode("utf-8")
        headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "JARVIS-Build-GitHub-Hub",
        }

        req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                record["status"] = "triggered"
                record["http_code"] = resp.status
        except urllib.error.HTTPError as e:
            record["status"] = "http_error"
            record["http_code"] = e.code
            record["reason"] = e.read().decode("utf-8", errors="replace")
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            record["status"] = "network_error"
            record["reason"] = str(e)

        self.config["builds"].append(record)
        self._save_config(self.config)
        return record

    def get_status(self) -> dict:
        return {
            "build_tool": self.config.get("build_tool", "buildozer"),
            "github_repo": (
                f"{self.config.get('github_username', '')}/"
                f"{self.config.get('github_repo', '')}"
            ).strip("/"),
            "token_env": self.config.get("github_token_env", "GITHUB_TOKEN"),
            "total_build_records": len(self.config.get("builds", [])),
            "config_file": str(self.config_path),
        }


def build_and_github_hub() -> dict:
    hub = BuildAndGitHubHub()
    env_info = hub.check_local_build_environment()
    status_info = hub.get_status()
    return {
        "hub_status": status_info,
        "local_build_check": env_info,
    }


if __name__ == "__main__":
    print(json.dumps(build_and_github_hub(), indent=2, ensure_ascii=False))

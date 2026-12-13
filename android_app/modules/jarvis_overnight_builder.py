import json
import os
import time
import urllib.request
import urllib.parse
from pathlib import Path
from modules.build_github_hub import BuildAndGitHubHub


class JarvisOvernightBuilder:
    """JARVIS முழு கண்ட்ரோல் எடுத்து இரவில் ஆட்டோமேட்டிக்கா APK பில்ட் செய்து டவுன்லோட் செய்யும் மாடியூல்."""

    def __init__(self, base_dir: str = "~/JARVIS"):
        self.base_dir = Path(os.path.expanduser(base_dir))
        self.download_dir = self.base_dir / "builds" / "apk"
        self.download_dir.mkdir(parents=True, exist_ok=True)
        self.hub = BuildAndGitHubHub(base_dir=str(self.base_dir))

    def run_full_overnight_build(
        self,
        workflow_file: str = "build_apk.yml",
        ref: str = "main",
        poll_interval_sec: int = 30,
        max_wait_minutes: int = 45,
    ) -> dict:
        print("[JARVIS] நைட்-பில்ட் ஏஜென்ட் இயங்கத் தொடங்குகிறது...")
        
        # 1. GitHub Workflow ட்ரிக்கர் செய்தல்
        trigger_res = self.hub.trigger_github_workflow(workflow_file=workflow_file, ref=ref)
        if trigger_res.get("status") != "triggered":
            print(f"[JARVIS Error] பில்ட் ட்ரிக்கர் செய்வதில் சிக்கல்: {trigger_res}")
            return trigger_res

        print("[JARVIS] GitHub-ல் APK பில்ட் வெற்றிகரமாகத் தொடங்கியது.")
        
        username = self.hub.config.get("github_username")
        repo = self.hub.config.get("github_repo")
        token_env = self.hub.config.get("github_token_env", "GITHUB_TOKEN")
        token = os.environ.get(token_env, "")

        headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "User-Agent": "JARVIS-Overnight-Builder",
        }

        # 2. GitHub பில்ட் நிலையைத் தொடர்ச்சியாகக் கண்காணித்தல் (Polling)
        runs_url = f"https://api.github.com/repos/{username}/{repo}/actions/runs?branch={ref}"
        start_time = time.time()
        max_wait_sec = max_wait_minutes * 60
        target_run_id = None

        while (time.time() - start_time) < max_wait_sec:
            print("[JARVIS] GitHub Actions நிலையைச் சரிபார்க்கிறது...")
            try:
                req = urllib.request.Request(runs_url, headers=headers)
                with urllib.request.urlopen(req, timeout=15) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                    runs = data.get("workflow_runs", [])
                    if runs:
                        latest_run = runs[0]
                        target_run_id = latest_run.get("id")
                        status = latest_run.get("status")
                        conclusion = latest_run.get("conclusion")

                        print(f"[JARVIS Status] Run ID: {target_run_id} | Status: {status} | Conclusion: {conclusion}")

                        if status == "completed":
                            if conclusion == "success":
                                print("[JARVIS] பில்ட் வெற்றிகரமாக முடிந்தது! APK டவுன்லோட் செய்யப்படுகிறது...")
                                break
                            else:
                                return {"status": "failed", "reason": f"GitHub பில்ட் தோல்வி: {conclusion}"}
            except Exception as e:
                print(f"[JARVIS Warning] நிலையைச் சரிபார்ப்பதில் சிறுகோளாறு: {e}")

            time.sleep(poll_interval_sec)

        if not target_run_id:
            return {"status": "timeout", "reason": "பில்ட் நேர வரம்பைக் கடந்துவிட்டது."}

        # 3. பில்ட் முடிந்ததும் Artifact (APK) ஃபைலைக் கண்டறிந்து டவுன்லோட் செய்தல்
        artifacts_url = f"https://api.github.com/repos/{username}/{repo}/actions/runs/{target_run_id}/artifacts"
        try:
            req = urllib.request.Request(artifacts_url, headers=headers)
            with urllib.request.urlopen(req, timeout=15) as resp:
                art_data = json.loads(resp.read().decode("utf-8"))
                artifacts = art_data.get("artifacts", [])
                if not artifacts:
                    return {"status": "error", "reason": "APK Artifact ஃபைல் எதுவும் கிடைக்கவில்லை."}

                download_url = artifacts[0].get("archive_download_url")
                apk_name = artifacts[0].get("name", "app-release") + ".zip"
                save_path = self.download_dir / apk_name

                print(f"[JARVIS] APK ஃபைலை டவுன்லோட் செய்கிறது: {save_path}")
                dl_req = urllib.request.Request(download_url, headers=headers)
                with urllib.request.urlopen(dl_req, timeout=60) as dl_resp, open(save_path, "wb") as out_file:
                    out_file.write(dl_resp.read())

                print(f"[JARVIS Complete] APK வெற்றிகரமாகச் சேமிக்கப்பட்டது: {save_path}")
                return {
                    "status": "ready_for_installation",
                    "apk_location": str(save_path),
                    "message": "காலையில் நீங்க இன்ஸ்டால் பண்றதுக்கு APK தயாரா இருக்கு!"
                }
        except Exception as e:
            return {"status": "download_failed", "reason": str(e)}


def start_overnight_build() -> dict:
    builder = JarvisOvernightBuilder()
    return builder.run_full_overnight_build()


if __name__ == "__main__":
    result = start_overnight_build()
    print(json.dumps(result, indent=2, ensure_ascii=False))

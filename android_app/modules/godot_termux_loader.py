import os
import json
import shutil
import subprocess

BASE_DIR = os.path.expanduser("~/JARVIS")
DATA_DIR = os.path.join(BASE_DIR, "data")
STATUS_FILE = os.path.join(DATA_DIR, "godot_termux_setup.json")


def check_environment():
    info = {
        "termux_prefix": os.environ.get("PREFIX", "/data/data/com.termux/files/usr"),
        "home_dir": os.path.expanduser("~"),
        "project_dir": BASE_DIR,
        "project_godot_exists": os.path.exists(os.path.join(BASE_DIR, "project.godot")),
        "godot_binary": shutil.which("godot") or shutil.which("godot4") or shutil.which("godot3"),
        "pkg_binary": shutil.which("pkg"),
        "adb_binary": shutil.which("adb"),
    }
    return info


def install_godot_in_termux():
    os.makedirs(DATA_DIR, exist_ok=True)
    env = check_environment()
    steps = []

    if env["pkg_binary"]:
        try:
            res = subprocess.run(
                ["pkg", "update", "-y"],
                capture_output=True,
                text=True,
                timeout=120,
            )
            steps.append({
                "step": "pkg_update",
                "returncode": res.returncode,
                "note": "Termux package list updated" if res.returncode == 0 else (res.stderr.strip() or "pkg update failed"),
            })
        except Exception as e:
            steps.append({"step": "pkg_update", "returncode": -1, "note": str(e)})

        for candidate in ["godot", "godot4", "godot3"]:
            try:
                ins = subprocess.run(
                    ["pkg", "install", "-y", candidate],
                    capture_output=True,
                    text=True,
                    timeout=180,
                )
                steps.append({
                    "step": f"pkg_install_{candidate}",
                    "returncode": ins.returncode,
                    "note": "Installed" if ins.returncode == 0 else "Not available in default Termux repo",
                })
                if ins.returncode == 0:
                    break
            except Exception as e:
                steps.append({"step": f"pkg_install_{candidate}", "returncode": -1, "note": str(e)})

    updated_env = check_environment()
    report = {
        "jarvis_integrated": True,
        "target": "Godot Android Editor inside Termux -> JARVIS",
        "environment": updated_env,
        "steps": steps,
        "honest_limitation": (
            "Termux CLI can check/install available Termux packages, "
            "but full Android APK export & phone Home screen app placement "
            "still require Godot Android Editor / Android build toolchain outside Termux sandbox restrictions."
        ),
    }

    with open(STATUS_FILE, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    return report


if __name__ == "__main__":
    out = install_godot_in_termux()
    print(json.dumps(out, indent=2, ensure_ascii=False))

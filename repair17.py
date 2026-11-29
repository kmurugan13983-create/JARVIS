from pathlib import Path
import shutil
import subprocess
import sys

p = Path("jarvis.py")
s = p.read_text()

if 'elif choice == "17":' in s:
    print("OPTION 17 BRANCH ALREADY EXISTS")
    sys.exit(0)

if "16. PHONE TRACKER HUB" not in s or 'elif choice == "11":' not in s:
    print("MENU MARKER ERROR - NO CHANGES")
    sys.exit(1)

backup = Path("jarvis.py.final_backup")
shutil.copy2(p, backup)

func = '''

def auto_engine_installer():
    import json
    import urllib.request
    import hashlib
    import shutil
    import subprocess

    print("\\n===== JARVIS AUTO ENGINE INSTALLER =====")
    if input("Download Godot Android Editor? YES/NO: ").strip().lower() not in ("yes", "y", "ஆம்"):
        print("Cancelled.")
        return

    try:
        req = urllib.request.Request(
            "https://api.github.com/repos/godotengine/godot/releases/latest",
            headers={"User-Agent": "JARVIS"}
        )
        with urllib.request.urlopen(req, timeout=30) as r:
            release = json.loads(r.read().decode())

        apk = next((a for a in release.get("assets", [])
                    if "android_editor" in a["name"].lower()
                    and a["name"].lower().endswith(".apk")), None)

        if not apk:
            print("Android Editor APK not found.")
            print(release.get("html_url", ""))
            return

        print("Version:", release.get("tag_name"))
        print("APK:", apk["name"])
        print("Size:", round(apk["size"] / 1048576, 2), "MB")

        folder = Path.home() / "storage" / "downloads"
        if not folder.is_dir():
            folder = Path.home() / "JARVIS" / "Downloads"
        folder.mkdir(parents=True, exist_ok=True)

        dest = folder / apk["name"]

        if input("Start download? YES/NO: ").strip().lower() not in ("yes", "y", "ஆம்"):
            return

        h = hashlib.sha256()
        count = 0
        req = urllib.request.Request(
            apk["browser_download_url"],
            headers={"User-Agent": "JARVIS"}
        )

        with urllib.request.urlopen(req, timeout=60) as r, dest.open("wb") as f:
            while True:
                data = r.read(1024 * 1024)
                if not data:
                    break
                f.write(data)
                h.update(data)
                count += len(data)
                print("\\rDownloaded: {:.1f} MB".format(count / 1048576), end="", flush=True)

        print()

        if count != apk["size"]:
            dest.unlink(missing_ok=True)
            print("SIZE VERIFICATION FAILED")
            return

        digest = apk.get("digest", "")
        if digest.startswith("sha256:") and h.hexdigest() != digest.split(":", 1)[1]:
            dest.unlink(missing_ok=True)
            print("SHA256 VERIFICATION FAILED")
            return

        print("DOWNLOAD VERIFICATION: PASS")
        print("APK:", dest)

        if input("Open Android installer? YES/NO: ").strip().lower() in ("yes", "y", "ஆம்"):
            opener = shutil.which("termux-open")
            if opener:
                subprocess.run([opener, str(dest)], check=False)
                print("Confirm installation on Android.")
            else:
                print("Open APK manually:", dest)

    except Exception as e:
        print("ENGINE INSTALLER ERROR:", e)

'''

s = s.replace("def main():", func + "\ndef main():", 1)

s = s.replace(
    "16. PHONE TRACKER HUB",
    "16. PHONE TRACKER HUB\n17. AUTO ENGINE INSTALLER",
    1
)

s = s.replace(
    '        elif choice == "11":',
    '        elif choice == "17":\n            auto_engine_installer()\n\n        elif choice == "11":',
    1
)

p.write_text(s)

result = subprocess.run(
    [sys.executable, "-m", "py_compile", "jarvis.py"],
    capture_output=True, text=True
)

if result.returncode:
    shutil.copy2(backup, p)
    print("ERROR: Original file restored.")
    print(result.stderr)
    sys.exit(1)

print("OPTION 17 INTEGRATION: PASS")
print("PYTHON SYNTAX: PASS")
print("BACKUP:", backup)

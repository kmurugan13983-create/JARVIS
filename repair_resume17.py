from pathlib import Path
import re

p = Path("jarvis.py")
src = p.read_text()

new = r'''def auto_engine_installer():
    import json
    import urllib.request
    import hashlib
    import shutil
    import subprocess
    import zipfile

    print("\n===== JARVIS AUTO ENGINE INSTALLER =====")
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
            return

        total = apk["size"]
        print("Version:", release.get("tag_name"))
        print("APK:", apk["name"])
        print("Size: {:.2f} MB".format(total / 1048576))

        folder = Path.home() / "storage" / "downloads"
        if not folder.is_dir():
            folder = Path.home() / "JARVIS" / "Downloads"
        folder.mkdir(parents=True, exist_ok=True)
        dest = folder / apk["name"]

        if input("Start or resume download? YES/NO: ").strip().lower() not in ("yes", "y", "ஆம்"):
            return

        existing = dest.stat().st_size if dest.exists() else 0
        if existing > total:
            dest.unlink()
            existing = 0

        if existing == total:
            print("Download already complete.")
        else:
            headers = {"User-Agent": "JARVIS"}
            if existing:
                headers["Range"] = "bytes={}-".format(existing)
                print("Resuming from {:.1f} MB".format(existing / 1048576))
            else:
                print("Starting download...")

            req = urllib.request.Request(apk["browser_download_url"], headers=headers)
            with urllib.request.urlopen(req, timeout=120) as r:
                status = getattr(r, "status", r.getcode())
                if existing and status == 206:
                    mode = "ab"
                else:
                    mode = "wb"
                    existing = 0
                count = existing

                with dest.open(mode) as f:
                    while True:
                        data = r.read(1024 * 1024)
                        if not data:
                            break
                        f.write(data)
                        count += len(data)
                        print("\rDownloaded: {:.1f}/{:.1f} MB".format(
                            count / 1048576, total / 1048576
                        ), end="", flush=True)
            print()

        actual = dest.stat().st_size
        if actual != total:
            print("DOWNLOAD INCOMPLETE:", actual, "/", total, "bytes")
            print("Partial file kept. Run Option 17 again to resume.")
            return

        digest = apk.get("digest", "")
        if digest.startswith("sha256:"):
            h = hashlib.sha256()
            with dest.open("rb") as f:
                for chunk in iter(lambda: f.read(1024 * 1024), b""):
                    h.update(chunk)
            if h.hexdigest() != digest.split(":", 1)[1]:
                print("SHA256 VERIFICATION FAILED")
                return
            print("SHA256 VERIFICATION: PASS")

        with zipfile.ZipFile(dest, "r") as z:
            if z.testzip() is not None:
                print("APK ARCHIVE CHECK FAILED")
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
        print("If download stopped, run Option 17 again.")
'''

pattern = r'(?ms)^def auto_engine_installer\(\):\n.*?(?=^def main\(\):)'
updated, n = re.subn(pattern, lambda m: new + "\n\n", src, count=1)

if n != 1:
    raise SystemExit("PATCH FAILED: installer function not found")

compile(updated, "jarvis.py", "exec")
Path("jarvis.py").write_text(updated)
print("OPTION 17 RESUME PATCH: PASS")
print("PYTHON SYNTAX: PASS")

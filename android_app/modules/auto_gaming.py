import re
import subprocess
from pathlib import Path

def auto_gaming():
    print("""
╔══════════════════════════════════╗
       JARVIS UNIVERSAL GAMING
╚══════════════════════════════════╝
1. Open installed Android Game
2. Open JARVIS-created Game
3. Find installed Game packages
4. Gaming control information
0. Back
""")
    choice = input("Gaming choice: ").strip()

    if choice == "1":
        result = subprocess.run(
            ["pm", "list", "packages", "--user", "0"],
            capture_output=True, text=True, timeout=20
        )
        packages = [
            x.replace("package:", "").strip()
            for x in result.stdout.splitlines()
            if x.startswith("package:")
        ]
        pattern = re.compile(
            r"game|roblox|minecraft|pubg|freefire|bgmi|clash|"
            r"candy|asphalt|codm|fortnite|genshin|mobilelegends",
            re.I
        )
        games = [p for p in packages if pattern.search(p)]

        print("\nDetected game packages:")
        for i, package in enumerate(games, 1):
            print(f"{i}. {package}")

        target = input(
            "\nGame number OR package name: "
        ).strip()

        if target.isdigit() and 1 <= int(target) <= len(games):
            package = games[int(target) - 1]
        else:
            package = target

        if not re.fullmatch(r"[A-Za-z0-9_.]+", package):
            print("Invalid package name.")
            return

        launched = subprocess.run(
            ["monkey", "-p", package, "1"],
            capture_output=True, text=True, timeout=20
        )
        if launched.returncode == 0:
            print("Game launch command sent:", package)
        else:
            print("Could not launch game:", launched.stderr or launched.stdout)

    elif choice == "2":
        root = Path.home() / "JARVIS" / "Games"
        files = list(root.glob("*/index.html")) if root.exists() else []
        if not files:
            print("No JARVIS-created games found.")
            return
        for i, file in enumerate(files, 1):
            print(f"{i}. {file.parent.name}")
        selected = input("Select game number: ").strip()
        if not selected.isdigit() or not 1 <= int(selected) <= len(files):
            print("Invalid selection.")
            return
        subprocess.run(["termux-open", str(files[int(selected)-1])])
        print("Game opening command sent.")

    elif choice == "3":
        result = subprocess.run(
            ["pm", "list", "packages", "--user", "0"],
            capture_output=True, text=True, timeout=20
        )
        for line in result.stdout.splitlines():
            print(line.replace("package:", ""))
        print("Use option 1 to launch a selected package.")

    elif choice == "4":
        print("""
JARVIS GAMING CONTROL STATUS

Installed game launching: Supported where Android permits.
JARVIS-created HTML games: Supported.
Universal automatic gameplay: Not enabled yet.

Automatic tapping, swiping and game decisions require
Android Accessibility or an authorized control service.
Different games use different controls and protections.
""")
    elif choice == "0":
        return
    else:
        print("Invalid choice.")

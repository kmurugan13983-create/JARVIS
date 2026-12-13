
import os
import sys
import json
import ast
import shutil
import subprocess
import platform
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

FEATURES = [
    "Wake Word System",
    "JARVIS AI Face",
    "Full Phone Automation",
    "AI Vision / Camera",
    "Advanced Brain Memory",
    "Self Coding AI",
    "Smart Home Control",
    "3D Open World Game Integration",
    "Multilingual AI",
    "Security Brain",
    "AI File Manager",
    "Auto Update System",
    "Smart Notifications",
    "Desktop Control",
    "Autonomous Task Agent"
]

def pause():
    input("\nEnter அழுத்தவும்...")

def header():
    print("\n========== JARVIS ADVANCED FEATURES ==========")

def status(name, state, detail=""):
    print(f"[{state}] {name}")
    if detail:
        print("     " + detail)

def safe_path(value):
    p = (ROOT / value).resolve()
    if p != ROOT and ROOT not in p.parents:
        raise ValueError("Project folder-க்கு வெளியே செல்ல முடியாது.")
    return p

def syntax_check():
    count = 0
    errors = 0
    for folder, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in
                   ("__pycache__", ".git", ".venv", "venv")]
        for filename in files:
            if filename.endswith(".py"):
                path = Path(folder) / filename
                count += 1
                try:
                    ast.parse(path.read_text(encoding="utf-8"),
                              filename=str(path))
                except Exception as e:
                    errors += 1
                    print("[SYNTAX ERROR]", path.relative_to(ROOT), e)
    print(f"\nPython files checked: {count}")
    print(f"Syntax errors: {errors}")
    return errors == 0

def security_brain():
    print("\n===== SECURITY BRAIN =====")
    print("Project:", ROOT)
    print("Python:", sys.version.split()[0])
    print("Platform:", platform.platform())

    suspicious = ("eval(", "exec(", "os.system(")
    found = 0

    for folder, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in
                   ("__pycache__", ".git", ".venv", "venv")]
        for filename in files:
            if filename.endswith(".py"):
                path = Path(folder) / filename
                try:
                    lines = path.read_text(
                        encoding="utf-8", errors="replace"
                    ).splitlines()
                    for number, line in enumerate(lines, 1):
                        if any(word in line for word in suspicious):
                            print("[REVIEW]", path.relative_to(ROOT),
                                  "line", number)
                            found += 1
                except OSError:
                    pass

    print("Potentially sensitive code patterns:", found)
    print("These are review warnings, not proof of malware.")
    print("No files were deleted or modified.")

def file_manager():
    print("\n===== JARVIS FILE MANAGER =====")
    print("Project root:", ROOT)
    print("1. List files")
    print("2. Search file")
    print("3. Read text file")
    print("4. Copy file")
    print("5. Move file")
    choice = input("Select: ").strip()

    try:
        if choice == "1":
            folder = safe_path(input("Folder (blank = project root): ").strip() or ".")
            for item in sorted(folder.iterdir()):
                print(("[DIR] " if item.is_dir() else "[FILE] ") + item.name)

        elif choice == "2":
            name = input("Search filename: ").strip().lower()
            for p in ROOT.rglob("*"):
                if p.is_file() and name in p.name.lower():
                    if "__pycache__" not in p.parts:
                        print(p.relative_to(ROOT))

        elif choice == "3":
            p = safe_path(input("File path: ").strip())
            if not p.is_file():
                print("File not found.")
            elif p.stat().st_size > 200000:
                print("File too large to display.")
            else:
                print(p.read_text(encoding="utf-8", errors="replace"))

        elif choice in ("4", "5"):
            src = safe_path(input("Source path: ").strip())
            dst = safe_path(input("Destination path: ").strip())
            if not src.is_file():
                print("Source file not found.")
            elif dst.exists():
                print("Destination already exists. Operation cancelled.")
            else:
                confirm = input("Confirm operation? YES/NO: ").strip()
                if confirm == "YES":
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    if choice == "4":
                        shutil.copy2(src, dst)
                    else:
                        shutil.move(str(src), str(dst))
                    print("Operation completed.")
                else:
                    print("Cancelled.")
        else:
            print("Invalid option.")
    except Exception as e:
        print("File Manager Error:", e)

def advanced_memory():
    path = DATA / "advanced_memory.json"
    try:
        if path.exists():
            memories = json.loads(path.read_text(encoding="utf-8"))
        else:
            memories = []

        print("\n===== ADVANCED MEMORY =====")
        print("1. Save memory")
        print("2. View memory")
        print("3. Clear memory")
        choice = input("Select: ").strip()

        if choice == "1":
            value = input("Memory text: ").strip()
            if value:
                memories.append({
                    "text": value,
                    "date": datetime.now().isoformat()
                })
                path.write_text(json.dumps(
                    memories, ensure_ascii=False, indent=2
                ), encoding="utf-8")
                print("Memory saved.")

        elif choice == "2":
            for i, item in enumerate(memories, 1):
                print(i, item.get("date"), item.get("text"))

        elif choice == "3":
            if input("Delete all advanced memories? YES/NO: ") == "YES":
                path.write_text("[]", encoding="utf-8")
                print("Advanced memory cleared.")
    except Exception as e:
        print("Memory Error:", e)

def auto_update():
    print("\n===== AUTO UPDATE SYSTEM =====")
    git = shutil.which("git")
    if not git:
        status("Git", "SETUP REQUIRED", "Install Git first.")
        return

    result = subprocess.run(
        [git, "-C", str(ROOT), "status", "--short"],
        capture_output=True, text=True
    )
    remote = subprocess.run(
        [git, "-C", str(ROOT), "remote", "-v"],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        status("Git repository", "SETUP REQUIRED",
               "This project is not configured as a Git repository.")
        return

    print("Git changes:")
    print(result.stdout or "No local changes reported.")
    print("Configured remote:")
    print(remote.stdout or "No remote configured.")
    print("Update download/install has NOT been run.")
    print("A trusted update source and user approval are required.")

def smart_notifications():
    print("\n===== SMART NOTIFICATIONS =====")
    command = shutil.which("termux-notification")
    if not command:
        status("Termux notifications", "SETUP REQUIRED",
               "Install and configure Termux:API.")
        return

    message = input("Notification message: ").strip()
    if not message:
        return

    result = subprocess.run(
        [command, "--title", "JARVIS", "--content", message],
        capture_output=True, text=True
    )
    if result.returncode == 0:
        status("Notification", "PASS", "Command completed.")
    else:
        status("Notification", "SETUP REQUIRED", result.stderr)

def phone_automation():
    print("\n===== PHONE AUTOMATION =====")
    checks = [
        ("Termux:API", "termux-battery-status"),
        ("Camera", "termux-camera-photo"),
        ("Microphone", "termux-microphone-record"),
        ("Notifications", "termux-notification")
    ]
    for label, command in checks:
        if shutil.which(command):
            status(label, "AVAILABLE",
                   "Command found; permission/runtime still needs testing.")
        else:
            status(label, "SETUP REQUIRED",
                   "Termux:API command not found.")

def camera_vision():
    print("\n===== AI VISION =====")
    if shutil.which("termux-camera-photo"):
        status("Camera command", "AVAILABLE",
               "Camera permission and image recognition model still required.")
    else:
        status("Camera", "SETUP REQUIRED",
               "Termux:API and Android camera permission required.")
    print("No camera is activated automatically.")

def wake_word():
    print("\n===== WAKE WORD SYSTEM =====")
    if shutil.which("termux-microphone-record"):
        status("Microphone command", "AVAILABLE",
               "Continuous listening and wake-word model are not configured.")
    else:
        status("Wake word", "SETUP REQUIRED",
               "Microphone access and speech recognition model required.")
    print("No background recording is started.")

def ai_face():
    print("\n===== JARVIS AI FACE =====")
    status("AI Face", "SETUP REQUIRED",
           "A UI/animation component and compatible display are required.")

def self_coding():
    print("\n===== SELF CODING AI =====")
    print("Python syntax checker:", "AVAILABLE")
    print("Automatic code rewriting:", "DISABLED")
    print("Safe mode: code suggestions only.")
    print("Use the syntax check before applying any code changes.")
    syntax_check()

def smart_home():
    print("\n===== SMART HOME =====")
    status("Smart Home", "SETUP REQUIRED",
           "Compatible smart-home device, network and authenticated endpoint required.")
    print("No device commands are sent.")

def game_integration():
    print("\n===== 3D GAME INTEGRATION =====")
    for name in ("project.godot", "main.gd", "main.tscn"):
        status(name, "AVAILABLE" if (ROOT / name).exists()
               else "SETUP REQUIRED")
    print("Godot runtime/game launch has not been tested.")

def multilingual():
    print("\n===== MULTILINGUAL AI =====")
    print("Interface supports Unicode text.")
    print("Tamil, English and other language AI responses require a configured AI provider.")
    status("Translation model", "SETUP REQUIRED",
           "No independent translation model is configured here.")

def desktop_control():
    print("\n===== DESKTOP CONTROL =====")
    if os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"):
        status("Display environment", "AVAILABLE",
               "Desktop control library and permissions still require setup.")
    else:
        status("Desktop control", "SETUP REQUIRED",
               "A compatible desktop session is not detected.")

def autonomous_agent():
    print("\n===== AUTONOMOUS TASK AGENT =====")
    print("Safe task planner. It does not execute arbitrary shell commands.")
    task = input("Describe your task: ").strip()
    if not task:
        return
    plan = {
        "task": task,
        "created": datetime.now().isoformat(),
        "status": "PLANNED - awaiting user action"
    }
    path = DATA / "agent_tasks.json"
    tasks = []
    if path.exists():
        try:
            tasks = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            tasks = []
    tasks.append(plan)
    path.write_text(json.dumps(tasks, ensure_ascii=False, indent=2),
                    encoding="utf-8")
    print("\nTask saved to:", path)
    print("The agent has not executed the task.")

def run_feature(number):
    actions = {
        1: wake_word,
        2: ai_face,
        3: phone_automation,
        4: camera_vision,
        5: advanced_memory,
        6: self_coding,
        7: smart_home,
        8: game_integration,
        9: multilingual,
        10: security_brain,
        11: file_manager,
        12: auto_update,
        13: smart_notifications,
        14: desktop_control,
        15: autonomous_agent
    }
    actions[number]()

def run():
    while True:
        header()
        for i, name in enumerate(FEATURES, 1):
            print(f"{i:2}. {name}")
        print("16. Run all basic safety checks")
        print("0. Back to JARVIS")

        choice = input("\nSelect feature: ").strip()
        if choice == "0":
            return
        elif choice == "16":
            security_brain()
            syntax_check()
            phone_automation()
        elif choice.isdigit() and 1 <= int(choice) <= 15:
            run_feature(int(choice))
        else:
            print("Invalid selection.")
        input("\nEnter அழுத்தவும்...")

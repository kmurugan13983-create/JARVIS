import os
import ast
import shutil
from pathlib import Path
from datetime import datetime

ROOT = Path.home() / "JARVIS"
BACKUP = ROOT / "backup"
BACKUP.mkdir(exist_ok=True)

print("\n===== JARVIS AUTO REPAIR =====")

passed = 0
failed = 0

def check(name, condition):
    global passed, failed
    if condition:
        print("[PASS]", name)
        passed += 1
    else:
        print("[FAIL]", name)
        failed += 1

# 1. Project check
check("JARVIS folder", ROOT.is_dir())

# 2. Main Python file
main = ROOT / "jarvis.py"
check("Main JARVIS file", main.is_file())

# 3. Python syntax
if main.is_file():
    try:
        ast.parse(main.read_text(encoding="utf-8"))
        check("Python syntax", True)
    except Exception as e:
        check("Python syntax", False)
        print("ERROR:", e)

# 4. Backup
if main.is_file():
    try:
        name = "jarvis_auto_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".py"
        shutil.copy2(main, BACKUP / name)
        check("Backup created", True)
    except Exception as e:
        check("Backup created", False)
        print(e)

# 5. Required files
for name in ["modules", "data", "android_app", "Games"]:
    check(name + " folder", (ROOT / name).is_dir())

# 6. Memory
memory = ROOT / "data"
check("Memory directory", memory.is_dir())

# 7. API configuration (never display secret keys)
try:
    source = main.read_text(encoding="utf-8")
    check("Gemini configuration reference", "GEMINI" in source.upper())
except Exception:
    check("Gemini configuration reference", False)

# 8. Project files
for name in ["project.godot", "main.gd", "main.tscn"]:
    check(name, (ROOT / name).is_file())

print("\n===== FINAL RESULT =====")
print("PASS:", passed)
print("FAIL:", failed)
print("JARVIS AUTO REPAIR CHECK FINISHED")
print("Note: This script checks and backs up files; it does not automatically modify broken code.")

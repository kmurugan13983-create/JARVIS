import py_compile
from pathlib import Path

files = [
    "jarvis_switch.py",
    "readiness.py",
    "ask_jarvis.py",
    "ask_what_you_need.py",
    "check_shortage.py",
    "coding_knowledge.py",
    "convert_to_app.py",
]

failed = []
for f in files:
    p = Path(f)
    if not p.exists():
        failed.append(f"{f} (missing)")
        continue
    try:
        py_compile.compile(str(p), doraise=True)
    except Exception as e:
        failed.append(f"{f} ({e})")

if not failed:
    print("PASS")
else:
    print("FAIL")
    for item in failed:
        print(" -", item)

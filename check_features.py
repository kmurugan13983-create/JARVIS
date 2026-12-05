import re
from pathlib import Path

root = Path(".")
py_files = sorted(root.rglob("*.py"))
print(f"Total .py files found: {len(py_files)}\n")

for f in py_files:
    if f.name == "check_features.py":
        continue
    text = f.read_text(encoding="utf-8", errors="ignore")
    # 1. Menu / numbered options like "19. Something" or "'19':"
    numbered = re.findall(r'(?m)^\s*["\']?(\d{1,2})[\.)\:]\s*(.+)$', text)
    # 2. Function / class / feature keywords
    defs = re.findall(r'(?m)^\s*(?:def|class)\s+([a-zA-Z0-9_]+)', text)
    if numbered or defs:
        print(f"=== {f} ===")
        if numbered:
            print(f"  Numbered entries ({len(numbered)}): " + ", ".join(f"{n}:{label.strip()[:35]}" for n, label in numbered[:40]))
        print(f"  Functions/Classes count: {len(defs)}")
        print()

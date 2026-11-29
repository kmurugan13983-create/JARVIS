import ast
from pathlib import Path

ROOT = Path.home() / "JARVIS"
MAIN = ROOT / "jarvis.py"

features = [
("Text AI", ["def chat", "GEMINI"]),
("Voice AI", ["def voice", "speak"]),
("Change AI Provider", ["def choose_provider", "provider"]),
("Internet Search", ["def search"]),
("Android Control", ["def android"]),
("Gaming Super Brain", ["gaming"]),
("YouTube Creator Assistant", ["youtube"]),
("Long-term Memory", ["memory"]),
("System Diagnostics", ["def diagnostics"]),
("Offline Mode ON/OFF", ["offline"]),
("Exit", ["exit"]),
("JARVIS INFINITY X LEGENDARY", ["infinity"]),
("AUTO GAME CREATOR", ["auto game"]),
("UNIVERSAL AUTO GAMING", ["universal"]),
("VOICE SYSTEM CONTROL", ["voice"]),
("PHONE TRACKER HUB", ["phone"]),
("AUTO ENGINE INSTALLER", ["engine"]),
]

source = MAIN.read_text(errors="replace")
lower = source.lower()

passed = 0
failed = 0

print("\n===== JARVIS 18-POINT FULL CHECK =====\n")

for i, (name, keywords) in enumerate(features, 1):
    ok = all(k.lower() in lower for k in keywords)

    if i == 1:
        try:
            ast.parse(source)
        except SyntaxError:
            ok = False

    print(f"[{'PASS' if ok else 'FAIL'}] {i:02d}. {name}")
    passed += int(ok)
    failed += int(not ok)

# Point 18: Check actual integration assets
modules = ROOT / "modules"
android = ROOT / "android_app"

module_files = list(modules.rglob("*")) if modules.is_dir() else []
android_files = list(android.rglob("*")) if android.is_dir() else []

module_files = [p for p in module_files if p.is_file()]
android_files = [p for p in android_files if p.is_file()]

integration_ok = bool(module_files and android_files)

# Validate Python module syntax
for path in module_files:
    if path.suffix == ".py":
        try:
            ast.parse(path.read_text(errors="replace"))
        except (SyntaxError, OSError):
            integration_ok = False
            print("Module problem:", path.name)

print("\nIntegration details:")
print("Module files:", len(module_files))
print("Android app files:", len(android_files))

print("[{}] 18. Additional System Integration".format(
    "PASS" if integration_ok else "FAIL"
))

passed += int(integration_ok)
failed += int(not integration_ok)

print("\n========== FINAL RESULT ==========")
print("TOTAL FEATURES:", 18)
print("PASS:", passed)
print("FAIL:", failed)
print("JARVIS 18-POINT CHECK FINISHED")
print("==================================")

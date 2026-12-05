import importlib, json, os, sys
from pathlib import Path

sys.path.insert(0, ".")
checks = []

def run(name, fn):
    try:
        res = fn()
        checks.append((name, True, str(res)))
    except Exception as e:
        checks.append((name, False, str(e)))

mods = [
    "modules.voice_profiles",
    "modules.person_lookup",
    "modules.voice_router",
    "modules.jarvis_core_apps",
    "modules.jarvis_embedded_ui",
]

for m in mods:
    run(f"import {m}", lambda mod=m: importlib.import_module(mod).__name__)

run("voice_profile_init", lambda: importlib.import_module("modules.voice_profiles").load_profile())
run("person_lookup_init", lambda: importlib.import_module("modules.person_lookup").search_name("test"))
run("voice_router_init", lambda: importlib.import_module("modules.voice_router").handle_voice("குரல் ஆண்"))
run("core_apps_init", lambda: importlib.import_module("modules.jarvis_core_apps").load_core_apps())
run("embedded_ui_init", lambda: importlib.import_module("modules.jarvis_embedded_ui").init_embedded_ui())
run("world_map_html_exists", lambda: Path("data/world_map.html").exists() or (_ for _ in ()).throw(FileNotFoundError("data/world_map.html missing")))

passed = all(ok for _, ok, _ in checks)
for name, ok, info in checks:
    print(f"[{'PASS' if ok else 'FAIL'}] {name} -> {info}")

if passed:
    print("CHECK_STATUS=PASS")
    sys.exit(0)
else:
    print("CHECK_STATUS=FAIL")
    sys.exit(1)

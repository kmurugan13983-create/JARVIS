import importlib, inspect, sys
from pathlib import Path
import jarvis_hub

sys.path.insert(0, ".")
ok_list = []
issue_list = []

for idx, (label, key) in enumerate(jarvis_hub.MENU_ITEMS, start=1):
    try:
        if key in {"text", "voice_control", "voice_assistant"}:
            vr = importlib.import_module("modules.voice_router")
            ca = importlib.import_module("modules.jarvis_core_apps")
            assert callable(vr.handle_voice) and callable(ca.handle_core_voice)
        elif key == "profile":
            m = importlib.import_module("modules.voice_profiles")
            assert callable(m.load_profile)
        elif key in {"lookup", "track"}:
            m = importlib.import_module("modules.person_lookup")
            assert callable(m.run_lookup) and callable(m.track_by_phone)
        elif key in {"map", "chrome", "google"}:
            m = importlib.import_module("modules.jarvis_core_apps")
            assert callable(m.open_location) and callable(m.open_chrome) and callable(m.open_google)
        elif key == "system":
            assert Path("check_jarvis.py").exists()
        elif key == "install":
            assert Path("install_jarvis_app.sh").exists()
        elif key == "inventory":
            assert Path("jarvis_inventory.py").exists()
        elif key == "knowledge":
            m = importlib.import_module("modules.knowledge_brain")
            assert callable(m.knowledge_count)
        elif key == "legendary":
            m = importlib.import_module("modules.legendary_brain")
        elif key == "privacy":
            m = importlib.import_module("modules.location_privacy")
        elif key == "phone_classic":
            m = importlib.import_module("modules.phone_tracker")
        elif key == "first_run":
            m = importlib.import_module("modules.first_run_setup")
        elif key == "repair":
            m = importlib.import_module("modules.self_heal")
        elif key == "game_creator":
            m = importlib.import_module("modules.game_creator")
        elif key == "auto_gaming":
            m = importlib.import_module("modules.auto_gaming")
        elif key == "grocery":
            assert Path("main.py").exists()
            importlib.import_module("main")
        else:
            adv = importlib.import_module("modules.advanced_features")
            assert callable(getattr(adv, "run_feature", None))
        ok_list.append(f"{idx}.{key}")
    except Exception as e:
        issue_list.append(f"{idx}.{key} ({e})")

print(f"ஜார்விஸ்: 32-ல {len(ok_list)} தயாரா இருக்கு சார்! | பிரச்சனை: {len(issue_list)}")
if ok_list:
    print("ரெடி:", ", ".join(ok_list))
if issue_list:
    print("சரி செய்ய வேண்டியவை:", ", ".join(issue_list))

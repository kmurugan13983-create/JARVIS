import importlib
import subprocess
from pathlib import Path

MENU_ITEMS = [
    ("1. Text Chat (டெக்ஸ்ட் சாட்)", "text"),
    ("2. Voice Control (வாய்ஸ் கண்ட்ரோல்)", "voice_control"),
    ("3. Voice Assistant (வாய்ஸ் அசிஸ்டென்ட்)", "voice_assistant"),
    ("4. Voice Profile - Name & Voice", "profile"),
    ("5. Person Lookup - Name & Details", "lookup"),
    ("6. Phone Track - Number & Location", "track"),
    ("7. World Map / Location", "map"),
    ("8. Chrome Browser", "chrome"),
    ("9. Google Search", "google"),
    ("10. System Check & Health", "system"),
    ("11. Install / Build APK", "install"),
    ("12. Inventory & File Scan", "inventory"),
    ("13. Knowledge Brain (Offline Q&A)", "knowledge"),
    ("14. Legendary Brain / Memory", "legendary"),
    ("15. Location Privacy Check", "privacy"),
    ("16. Phone Lookup Backup / Classic", "phone_classic"),
    ("17. First Run Setup", "first_run"),
    ("18. Auto Repair & Self Heal", "repair"),
    ("19. Game Creator", "game_creator"),
    ("20. Auto Gaming Mode", "auto_gaming"),
    ("21. Grocery Autopilot", "grocery"),
    ("22. YouTube Assistant", "youtube"),
    ("23. API Keys & Config Check", "api_config"),
    ("24. Security Brain & Audit", "security"),
    ("25. File Manager", "file_manager"),
    ("26. Smart Notifications", "notifications"),
    ("27. Phone Automation", "phone_auto"),
    ("28. Camera Vision", "camera"),
    ("29. Wake Word Listener", "wake_word"),
    ("30. AI Face / UI", "ai_face"),
    ("31. Smart Home Control", "smart_home"),
    ("32. Autonomous Agent", "agent"),
    ("33. Phone Password, Call History & Privacy Call", "call_privacy"),
    ("34. JARVIS Assistant", "jarvis_assistant"),
    ("35. Mini JARVIS Cloud Bridge", "mini_cloud"),
]

def show_greeting_and_menu():
    print("\n" + "=" * 54)
    print("JARVIS: வணக்கம்! உங்களுக்கு என்ன உதவி வேணும்? (32 Options)")
    print("=" * 54)
    for label, _ in MENU_ITEMS:
        print(f"  {label}")
    print("  0. Exit (வெளியேறு)")
    print("=" * 54)

def run_choice(choice):
    c = str(choice).strip().lower()
    if c in {"0", "exit", "quit", "வெளியேறு"}:
        print("JARVIS: சரி சார், தேவைப்பட்டா கூப்பிடுங்க.")
        return False

    selected_key = None
    if c.isdigit():
        num = int(c)
        if 1 <= num <= len(MENU_ITEMS):
            selected_key = MENU_ITEMS[num - 1][1]
    else:
        for label, key in MENU_ITEMS:
            if c in label.lower() or key in c:
                selected_key = key
                break

    if not selected_key:
        print(f"JARVIS: '{choice}' புரியல சார். 1 முதல் {len(MENU_ITEMS)} வரை நம்பர் கொடுங்க.")
        return True

    try:
        if selected_key == "profile":
            mod = importlib.import_module("modules.voice_profiles")
            print(mod.load_profile())
        elif selected_key == "lookup":
            name = input("Enter name / initial to search: ").strip()
            mod = importlib.import_module("modules.person_lookup")
            print(mod.run_lookup(name, show_detail=True))
        elif selected_key == "track":
            ph = input("Enter phone number to track: ").strip()
            mod = importlib.import_module("modules.person_lookup")
            print(mod.track_by_phone(ph))
        elif selected_key == "map":
            mod = importlib.import_module("modules.jarvis_core_apps")
            ui = importlib.import_module("modules.jarvis_embedded_ui")
            print(ui.init_embedded_ui())
            print(mod.open_location(world_view=True))
        elif selected_key == "chrome":
            url = input("Enter URL (blank for home): ").strip()
            mod = importlib.import_module("modules.jarvis_core_apps")
            print(mod.open_chrome(url))
        elif selected_key == "google":
            q = input("Enter search query: ").strip()
            mod = importlib.import_module("modules.jarvis_core_apps")
            print(mod.open_google(q))
        elif selected_key == "system":
            subprocess.run(["python3", "check_jarvis.py"], check=False)
        elif selected_key == "install":
            subprocess.run(["bash", "install_jarvis_app.sh"], check=False)
        elif selected_key == "inventory":
            if Path("jarvis_inventory.py").exists():
                subprocess.run(["python3", "jarvis_inventory.py"], check=False)
            else:
                print("jarvis_inventory.py not found.")
        elif selected_key == "knowledge":
            mod = importlib.import_module("modules.knowledge_brain")
            print("Knowledge count:", mod.knowledge_count())
        elif selected_key == "legendary":
            mod = importlib.import_module("modules.legendary_brain")
            print(mod.legendary_menu() if hasattr(mod, "legendary_menu") else dir(mod))
        elif selected_key == "privacy":
            mod = importlib.import_module("modules.location_privacy")
            print(mod.privacy_check() if hasattr(mod, "privacy_check") else dir(mod))
        elif selected_key == "phone_classic":
            mod = importlib.import_module("modules.phone_tracker")
            print(mod.phone_tracker_menu() if hasattr(mod, "phone_tracker_menu") else dir(mod))
        elif selected_key == "first_run":
            mod = importlib.import_module("modules.first_run_setup")
            print(mod.run_first_run_setup() if hasattr(mod, "run_first_run_setup") else dir(mod))
        elif selected_key == "repair":
            mod = importlib.import_module("modules.self_heal")
            print(mod.run_full_auto_repair() if hasattr(mod, "run_full_auto_repair") else dir(mod))
        elif selected_key == "game_creator":
            mod = importlib.import_module("modules.game_creator")
            print(mod.game_creator() if hasattr(mod, "game_creator") else dir(mod))
        elif selected_key == "auto_gaming":
            mod = importlib.import_module("modules.auto_gaming")
            print(mod.auto_gaming() if hasattr(mod, "auto_gaming") else dir(mod))
        elif selected_key == "grocery":
            if Path("main.py").exists():
                mod = importlib.import_module("main")
                print(mod.grocery_autopilot_hub() if hasattr(mod, "grocery_autopilot_hub") else dir(mod))
            else:
                print("main.py not found.")
        elif selected_key in {"text", "voice_control", "voice_assistant"}:
            cmd = input(f"[{selected_key}] Enter command: ").strip()
            vr = importlib.import_module("modules.voice_router")
            ca = importlib.import_module("modules.jarvis_core_apps")
            core_res = ca.handle_core_voice(cmd)
            print(core_res if core_res is not None else vr.handle_voice(cmd))
        elif selected_key == "call_privacy":
            print("JARVIS [33]: Phone Password, Call History & Privacy Call / Lost Phone Call ready.")
            for mod_name in ("modules.security_call_flow", "modules.phone_tracker", "modules.location_privacy"):
                try:
                    m = importlib.import_module(mod_name)
                    print("  Loaded:", mod_name)
                except Exception as e:
                    print("  Skip:", mod_name, "->", e)
        elif selected_key == "mini_cloud":
            mjc = importlib.import_module("main_jarvis_cloud")
            mjc.open_main_jarvis_cloud()
        elif selected_key == "jarvis_assistant":
            try:
                aj = importlib.import_module("assistant_jarvis")
                print(aj.ask_everything_ok() if hasattr(aj, "ask_everything_ok") else dir(aj))
            except Exception as e:
                print("JARVIS Assistant error:", e)
        else:
            adv = importlib.import_module("modules.advanced_features")
            if hasattr(adv, "run_feature"):
                print(adv.run_feature(selected_key))
            else:
                print(f"[{selected_key}] module loaded.")
    except Exception as e:
        print(f"JARVIS: Error running '{selected_key}' -> {e}")

    return True

def main():
    while True:
        show_greeting_and_menu()
        try:
            user_in = input("Your choice / command: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nJARVIS: Exiting.")
            break
        if not run_choice(user_in):
            break

if __name__ == "__main__":
    main()


def run_choice_36(prompt: str = "35 + boost + auto repair + mega boost + mega knowledge"):
    from modules.mega_boost_36 import MEGA_BOOST_36
    return MEGA_BOOST_36.run_slot_36(prompt)

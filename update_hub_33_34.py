from pathlib import Path

hub_path = Path("jarvis_hub.py")
code = hub_path.read_text(encoding="utf-8")

target_menu = '    ("32. Autonomous Agent", "agent"),\n]'
replacement_menu = (
    '    ("32. Autonomous Agent", "agent"),\n'
    '    ("33. Phone Password, Call History & Privacy Call", "call_privacy"),\n'
    '    ("34. JARVIS Assistant", "jarvis_assistant"),\n'
    ']'
)

if target_menu in code and '"call_privacy"' not in code:
    code = code.replace(target_menu, replacement_menu, 1)

target_else = '        else:\n            adv = importlib.import_module("modules.advanced_features")'
replacement_handlers = (
    '        elif selected_key == "call_privacy":\n'
    '            print("JARVIS [33]: Phone Password, Call History & Privacy Call / Lost Phone Call ready.")\n'
    '            for mod_name in ("modules.security_call_flow", "modules.phone_tracker", "modules.location_privacy"):\n'
    '                try:\n'
    '                    m = importlib.import_module(mod_name)\n'
    '                    print("  Loaded:", mod_name)\n'
    '                except Exception as e:\n'
    '                    print("  Skip:", mod_name, "->", e)\n'
    '        elif selected_key == "jarvis_assistant":\n'
    '            try:\n'
    '                aj = importlib.import_module("assistant_jarvis")\n'
    '                print(aj.ask_everything_ok() if hasattr(aj, "ask_everything_ok") else dir(aj))\n'
    '            except Exception as e:\n'
    '                print("JARVIS Assistant error:", e)\n'
    '        else:\n'
    '            adv = importlib.import_module("modules.advanced_features")'
)

if target_else in code and '"call_privacy"' not in code.split("def run_choice")[1]:
    code = code.replace(target_else, replacement_handlers, 1)

hub_path.write_text(code, encoding="utf-8")
print("32 -> Autonomous Agent, 33 -> Call/Privacy, 34 -> JARVIS Assistant updated in jarvis_hub.py")

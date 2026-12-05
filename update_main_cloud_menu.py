from pathlib import Path

hub_path = Path("jarvis_hub.py")
code = hub_path.read_text(encoding="utf-8")

old_block = (
    '        elif selected_key == "mini_cloud":\n'
    '            mc = importlib.import_module("modules.mini_jarvis_cloud")\n'
    '            print(mc.main_jarvis_owner_prompt())\n'
)

new_block = (
    '        elif selected_key == "mini_cloud":\n'
    '            mjc = importlib.import_module("main_jarvis_cloud")\n'
    '            mjc.open_main_jarvis_cloud()\n'
)

if old_block in code:
    code = code.replace(old_block, new_block, 1)
    hub_path.write_text(code, encoding="utf-8")
    print("Option 35 now opens Main JARVIS Cloud directly.")
else:
    print("Check mini_cloud block in jarvis_hub.py")

from pathlib import Path

hub_path = Path("jarvis_hub.py")
code = hub_path.read_text(encoding="utf-8")

marker = '        elif selected_key == "jarvis_assistant":'
addition = (
    '        elif selected_key == "mini_cloud":\n'
    '            mc = importlib.import_module("modules.mini_jarvis_cloud")\n'
    '            print("Main JARVIS Cloud Bridge ready. Owner:", mc.BRIDGE.owner)\n'
)

if marker in code and "modules.mini_jarvis_cloud" not in code:
    code = code.replace(marker, addition + marker, 1)

if '"35. Mini JARVIS Cloud Bridge"' not in code:
    code = code.replace(
        '    ("34. JARVIS Assistant", "jarvis_assistant"),\n]',
        '    ("34. JARVIS Assistant", "jarvis_assistant"),\n    ("35. Mini JARVIS Cloud Bridge", "mini_cloud"),\n]',
        1,
    )

hub_path.write_text(code, encoding="utf-8")
print("Mini JARVIS Cloud Bridge wired into jarvis_hub.py")

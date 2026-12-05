from pathlib import Path

p = Path("modules/mini_jarvis_cloud.py")
code = p.read_text(encoding="utf-8")

code = code.replace(
    '"routed_to_main_brain": f"{self.mini_to_main_brain_share}% (from Mini 100%)"',
    '"routed_to_main_brain": f"{self.mini_to_main_brain_share}% (from Mini 100%)",',
)

p.write_text(code, encoding="utf-8")
print("Fixed syntax in modules/mini_jarvis_cloud.py")

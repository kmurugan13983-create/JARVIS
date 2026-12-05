from pathlib import Path

p = Path("modules/mini_jarvis_cloud.py")
code = p.read_text(encoding="utf-8")

code = code.replace(
    "self.main_brain_capacity = 100\n        self.mini_brain_capacity = 20",
    "self.mini_total_brain = 100\n        self.mini_brain_capacity = 20\n        self.mini_to_main_brain_share = 80",
)

code = code.replace(
    '"brain_share_percent": self.mini_brain_capacity,\n            "main_brain_reference_percent": self.main_brain_capacity,',
    '"mini_total_brain_percent": self.mini_total_brain,\n            "brain_share_percent": self.mini_brain_capacity,\n            "routed_to_main_brain_percent": self.mini_to_main_brain_share,',
)

code = code.replace(
    '"main_brain": f"{self.main_brain_capacity}%",\n            "mini_brain": f"{self.mini_brain_capacity}%",',
    '"mini_brain": f"{self.mini_brain_capacity}% (of 100%)",\n            "routed_to_main_brain": f"{self.mini_to_main_brain_share}% (from Mini 100%)"',
)

p.write_text(code, encoding="utf-8")

mjc = Path("main_jarvis_cloud.py")
mcode = mjc.read_text(encoding="utf-8")
mcode = mcode.replace(
    'f"Main Brain: {report[\'main_brain\']} | "\n        f"Mini Brain: {report[\'mini_brain\']} | "',
    'f"Mini Brain: {report[\'mini_brain\']} | "\n        f"To Main JARVIS: {report[\'routed_to_main_brain\']} | "',
)
mjc.write_text(mcode, encoding="utf-8")
print("Updated: Mini 100% -> Mini 20% + Main JARVIS 80%.")

import json
from pathlib import Path

if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("mini_jarvis_manifest.json").read_text(encoding="utf-8"))
    print("Mini JARVIS Installed | Brain Share:", data["mini_brain_percent"], "% local /", data["main_brain_percent"], "% Main JARVIS")

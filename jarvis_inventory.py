import ast, json
from pathlib import Path

ROOT = Path(".")

EXPECTED_FEATURES = {
    "Voice Profiles (பேரு & குரல் மாற்றுதல்)": ["voice_profiles.py", "jarvis_profile.json"],
    "Person Lookup & Phone Track (பெயர்/போன்/இடம்)": ["person_lookup.py", "people_db.json"],
    "Voice Router (வாய்ஸ் கமெண்ட் கண்ட்ரோல்)": ["voice_router.py"],
    "Core Apps (லொகேஷன், குரோம், கூகுள்)": ["jarvis_core_apps.py", "core_apps.json"],
    "Embedded UI & World Map (WebView / Leaflet மேப்)": ["jarvis_embedded_ui.py", "world_map.html"],
    "System Check & Install Script": ["check_jarvis.py", "install_jarvis_app.sh"],
    "Talk / TTS Voice Output (வாய்ஸ் பேச்சு)": ["tts", "speak", "talk"],
    "Phone Call / Dialer (போன் கால்)": ["dial", "call", "phone_call"],
    "Built APK File (ஆப் ஃபைல்)": [".apk"],
}

files = sorted([
    p for p in ROOT.rglob("*")
    if p.is_file() and p.suffix in {".py", ".sh", ".html", ".json", ".apk"}
    and "__pycache__" not in p.parts
])

py_files = [p for p in files if p.suffix == ".py"]
sh_files = [p for p in files if p.suffix == ".sh"]
data_files = [p for p in files if p.suffix in {".json", ".html"}]
apk_files = [p for p in files if p.suffix == ".apk"]

all_names_blob = "\n".join(str(p).lower() for p in files)
all_code_blob = "\n".join(
    p.read_text(encoding="utf-8", errors="ignore").lower()
    for p in py_files + sh_files
)

print("=== JARVIS கோப்புகள் எண்ணிக்கை ===")
print(f"மொத்த கோப்பு/டேட்டா ஃபைல்கள் : {len(files)}")
print(f"  - Python (.py)             : {len(py_files)}")
print(f"  - Shell (.sh)              : {len(sh_files)}")
print(f"  - Data/Map (.json/.html)   : {len(data_files)}")
print(f"  - APK (.apk)               : {len(apk_files)}")

print("\n=== உள்ளே இருக்கும் ஃபைல்கள் & Functions ===")
for p in files:
    extra = ""
    if p.suffix == ".py":
        try:
            tree = ast.parse(p.read_text(encoding="utf-8", errors="ignore"))
            funcs = [n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
            if funcs:
                extra = f"  -> functions: {', '.join(funcs)}"
        except Exception as e:
            extra = f"  -> parse error: {e}"
    print(f"• {p}{extra}")

print("\n=== எது இருக்கு? எது இன்னும் இல்லை? ===")
present_count = 0
missing_count = 0
for label, needles in EXPECTED_FEATURES.items():
    found = any(n.lower() in all_names_blob or n.lower() in all_code_blob for n in needles)
    if found:
        present_count += 1
        print(f"[இருக்கு] {label}")
    else:
        missing_count += 1
        print(f"[இல்லை] {label}")

print(f"\nமொத்தம் செக் செய்த பிரிவுகள்: {len(EXPECTED_FEATURES)} | இருப்பவை: {present_count} | இல்லாதவை: {missing_count}")

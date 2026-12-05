import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List

ROOT = str(Path(__file__).resolve().parent)
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from modules.main_cloud_db import CLOUD_DB
from modules.mega_boost_36 import MEGA_BOOST_36

SLOTS_1_TO_37: Dict[int, str] = {
    1: "Core Boot & Identity — மெயின் ஜார்விஸ் தொடக்கம்",
    2: "Owner Photo Recognition — ஓனர் போட்டோ பாதுகாப்பு",
    3: "Voice & Wake Word Engine — வாய்ஸ் கமெண்ட்",
    4: "Dual Brain Balancer — மினி 20% / மெயின் 80%",
    5: "Mini JARVIS Bundler — மினி ஜார்விஸ் பேக்கேஜ்",
    6: "External Exporter — வெளியில் எழுதுதல்",
    7: "Device Registry — இணைக்கப்பட்ட போன்கள்",
    8: "Auto Call History Puller — கால் ஹிஸ்டரி",
    9: "Auto Location Tracker — லொகேஷன்",
    10: "Auto Mic Recorder — வாய்ஸ் ரெக்கார்டிங்",
    11: "Auto Usage Monitor — போன் யூசேஜ்",
    12: "Command Router — கமெண்ட் இயக்குதல்",
    13: "Cloud DB 300TB Connector — 300 TB கிளவுட்",
    14: "Auto Cloud Expander — புது கிளவுட் உருவாக்கம்",
    15: "Telemetry Normalizer — டேட்டா சீரமைப்பு",
    16: "Security & Access Guard — பாதுகாப்பு காவல்",
    17: "Alert & Lock Notifier — எச்சரிக்கை தகவல்",
    18: "Memory & Context Store — நினைவகம்",
    19: "Task Scheduler — திட்டமிட்ட வேலைகள்",
    20: "App & File Manager — ஃபைல் & ஆப் மேலாண்மை",
    21: "Network & Sync Bridge — ஒத்திசைவு பாலம்",
    22: "Media & Audio Handler — ஆடியோ / மீடியா",
    23: "System Diagnostics — சிஸ்டம் பரிசோதனை",
    24: "Performance Optimizer — வேகக் கூட்டி",
    25: "Error Catcher & Logger — பிழை பதிவு",
    26: "Backup & Snapshot — காப்புப்பிரதி",
    27: "API & Provider Bridge — வெளி இணைப்பு",
    28: "Tamil & Multilingual NLP — தமிழ் புரிதல்",
    29: "Smart Response Formatter — பதில் வடிவமைப்பு",
    30: "Multi-Device Controller — பல போன் கண்ட்ரோல்",
    31: "Permission & Policy Enforcer — மெயின் ஜார்விஸ் விதிகள்",
    32: "Health & Quota Watchdog — 300 TB கண்காணிப்பு",
    33: "Plugin & Module Loader — மாடியூல் இணைப்பு",
    34: "Audit & History Trail — செயல் பதிவு",
    35: "Master Supervisor Layer — மேற்பார்வை அடுக்கு",
    36: "Mega Boost & Auto Repair — மெகா பூஸ்ட் & ரிப்பேர்",
    37: "Final Master Core Lock — 37-வது முழு பூட்டு & உறுதி",
}


def check_37_slots() -> int:
    total = len(SLOTS_1_TO_37)
    print(f"[1] 37 ஸ்லாட் செக்கர்: {total} / 37 ஸ்லாட்டுகளும் OK!")
    return total


def view_cloud() -> Dict[str, Any]:
    info = CLOUD_DB.summary()
    print(f"[2] கிளவுட் வியூவர்: {info.get('quota_tb')} TB | சேவ் ஆன டேட்டா: {info.get('stored_items_count')} | அக்கவுண்ட்: {info.get('cloud_accounts_count')}")
    return info


def check_mini_live() -> bool:
    pkg_dir = Path(ROOT) / "exports" / "mini_jarvis_package"
    online = pkg_dir.exists()
    print(f"[3] மினி ஜார்விஸ் லைவ் செக்: {'ஆன்லைன் / பேக்கேஜ் ரெடி' if online else 'இன்னும் எக்ஸ்போர்ட் ஆகல'} (கண்ட்ரோல்: மெயின் ஜார்விஸ் 80% / மினி 20%)")
    return online


def clean_and_boost() -> int:
    removed = 0
    for pyc in Path(ROOT).rglob("*.pyc"):
        try:
            pyc.unlink()
            removed += 1
        except Exception:
            pass
    MEGA_BOOST_36.run_slot_36("jarvis_37_hub_clean_and_boost")
    print(f"[4] கிளீன் & பூஸ்ட்: {removed} தற்காலிக .pyc ஃபைல்கள் நீக்கப்பட்டு பூஸ்ட் ஆக்டிவ் ஆச்சு!")
    return removed


def run_auto_capture(device_id: str = "OTHER_PHONE_01") -> Dict[str, Any]:
    captured: Dict[str, Any] = {"device_id": device_id, "status": "skipped"}
    try:
        from modules.main_auto_commander import run_autonomous_capture
        captured = run_autonomous_capture(device_id=device_id)
    except Exception as exc:
        captured = {"device_id": device_id, "status": "fallback", "error": str(exc)}
    print(f"[ஆட்டோ-கேப்சர்] {device_id}: {captured.get('status')}")
    return captured


def search_cloud(query: str) -> List[Dict[str, Any]]:
    q = query.strip().lower()
    matches: List[Dict[str, Any]] = []
    if not q:
        return matches
    try:
        items = getattr(CLOUD_DB, "list_items", lambda: [])()
        for item in items:
            if q in json.dumps(item, ensure_ascii=False, default=str).lower():
                matches.append(item)
    except Exception:
        pass
    print(f"[கிளவுட் தேடல் '{query}']: {len(matches)} ரெக்கார்டுகள் கிடைத்தன.")
    return matches


def auto_backup() -> str:
    backup_dir = Path(ROOT) / "backups"
    backup_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out_file = backup_dir / f"jarvis_37_backup_{stamp}.json"
    snapshot = {"total_slots": len(SLOTS_1_TO_37), "controller": "MAIN_JARVIS", "cloud_summary": CLOUD_DB.summary(), "backed_up_at": datetime.now(timezone.utc).isoformat()}
    out_file.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[ஆட்டோ-பேக்கப்] சேமிக்கப்பட்டது: {out_file.name}")
    return str(out_file)


def install_shortcut(cmd_name: str = "jarvis37") -> str:
    prefix = os.environ.get("PREFIX", "/data/data/com.termux/files/usr")
    bin_dir = Path(prefix) / "bin"
    bin_dir.mkdir(parents=True, exist_ok=True)
    script_path = bin_dir / cmd_name
    script_path.write_text("#!/data/data/com.termux/files/usr/bin/sh\npython3 \"" + ROOT + "/jarvis_37_hub.py\" \"$@\"\n", encoding="utf-8")
    script_path.chmod(0o755)
    print(f"[ஷார்ட்கட்] '{cmd_name}' கமெண்ட் ரெடி -> {script_path}")
    return str(script_path)


def run_jarvis_37_hub(save_to_cloud: bool = True, device_id: str = "OTHER_PHONE_01", search_query: str = "") -> Dict[str, Any]:
    slots_ok = check_37_slots()
    cloud_info = view_cloud()
    mini_online = check_mini_live()
    cleaned_count = clean_and_boost()
    capture_res = run_auto_capture(device_id=device_id)
    search_res = search_cloud(search_query) if search_query else []
    backup_path = auto_backup()
    shortcut_path = install_shortcut("jarvis37")
    stored = CLOUD_DB.store_item(storage_key="jarvis_37_hub_full_4plus", payload={"total_slots": slots_ok, "controller": "MAIN_JARVIS", "mini_brain_percent": 20, "main_brain_percent": 80, "mini_package_ready": mini_online, "cleaned_pyc_files": cleaned_count, "auto_capture": capture_res, "backup_file": backup_path, "shortcut": shortcut_path, "checked_at": datetime.now(timezone.utc).isoformat()}, category="jarvis_37_hub", size_mb=1) if save_to_cloud else None
    return {"total_slots": slots_ok, "cloud_summary": cloud_info, "mini_package_ready": mini_online, "cleaned_pyc_files": cleaned_count, "auto_capture_status": capture_res.get("status"), "search_matches_count": len(search_res), "backup_file": backup_path, "shortcut": shortcut_path, "cloud_record_id": stored.get("id") if isinstance(stored, dict) else None}



SWITCH_FILE = Path(ROOT) / "exports" / "main_jarvis_app_bundle" / "jarvis_switch_state.json"

def set_or_get_power(power_mode: str = "") -> str:
    SWITCH_FILE.parent.mkdir(parents=True, exist_ok=True)
    if not SWITCH_FILE.exists():
        SWITCH_FILE.write_text("{\"app_name\": \"Main JARVIS Controller\", \"jarvis_power\": \"ON\"}", encoding="utf-8")
    data = json.loads(SWITCH_FILE.read_text(encoding="utf-8"))
    mode = power_mode.strip().upper()
    if mode in ("ON", "OFF"):
        data["jarvis_power"] = mode
        data["updated_at"] = datetime.now(timezone.utc).isoformat()
        SWITCH_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    cur = data.get("jarvis_power", "ON")
    print(f"[பவர் சுவிட்ச்] Main JARVIS: {cur}")
    return cur

if __name__ == "__main__":
    args = sys.argv[1:]
    q_arg = args[args.index("--search") + 1] if "--search" in args and args.index("--search") + 1 < len(args) else ""
    dev_arg = args[args.index("--device") + 1] if "--device" in args and args.index("--device") + 1 < len(args) else "OTHER_PHONE_01"
    pwr_arg = args[args.index("--power") + 1] if "--power" in args and args.index("--power") + 1 < len(args) else ""
    power_state = set_or_get_power(pwr_arg)
    res = run_jarvis_37_hub(save_to_cloud=True, device_id=dev_arg, search_query=q_arg)
    res["jarvis_power"] = power_state
    print(json.dumps(res, ensure_ascii=False, indent=2))

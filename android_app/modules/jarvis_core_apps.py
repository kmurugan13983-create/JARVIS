import json, urllib.parse
from pathlib import Path

CFG = Path("data/core_apps.json")

DEFAULT_CFG = {
    "location": {"enabled": True, "mode": "world_map", "default_query": "World Map"},
    "chrome": {"enabled": True, "home_url": "https://www.google.com"},
    "google": {"enabled": True, "search_base": "https://www.google.com/search?q="},
}

def load_core_apps():
    CFG.parent.mkdir(parents=True, exist_ok=True)
    if CFG.exists():
        return json.loads(CFG.read_text(encoding="utf-8"))
    CFG.write_text(json.dumps(DEFAULT_CFG, ensure_ascii=False, indent=2), encoding="utf-8")
    return dict(DEFAULT_CFG)

def open_location(query=None, world_view=True):
    cfg = load_core_apps()
    q = (query or "").strip() or ("World Map" if world_view else cfg["location"]["default_query"])
    url = "https://www.google.com/maps/search/?api=1&query=" + urllib.parse.quote(q)
    return {"app": "location", "status": "ready", "mode": "world_map" if world_view else "place", "query": q, "url": url}

def open_chrome(url=None):
    cfg = load_core_apps()
    target = (url or "").strip() or cfg["chrome"]["home_url"]
    if not target.startswith(("http://", "https://")):
        target = "https://" + target
    return {"app": "chrome", "status": "ready", "url": target}

def open_google(query=""):
    cfg = load_core_apps()
    q = (query or "").strip()
    url = cfg["google"]["search_base"] + urllib.parse.quote(q) if q else cfg["chrome"]["home_url"]
    return {"app": "google", "status": "ready", "query": q, "url": url}

def handle_core_voice(text):
    t = (text or "").strip()
    low = t.lower()
    if any(k in low for k in ["world map", "வேர்ல்டு மேப்", "லொகேஷன்", "location", "மேப்", "map"]):
        return open_location(world_view=True)
    if any(k in low for k in ["chrome", "க்ரோம்", "குரோம்"]):
        return open_chrome()
    if any(k in low for k in ["google", "கூகுள்"]):
        q = t.replace("கூகுள்", "").replace("google", "", 1).strip()
        return open_google(q)
    return None

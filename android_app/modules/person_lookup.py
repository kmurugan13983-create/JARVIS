import json, urllib.parse
from pathlib import Path

DB = Path("data/people_db.json")

def _load():
    DB.parent.mkdir(parents=True, exist_ok=True)
    if DB.exists():
        return json.loads(DB.read_text(encoding="utf-8"))
    d = []
    DB.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    return d

def search_name(name, initial=None):
    q = (name or "").strip().lower()
    init = (initial or "").strip().lower()
    rows = [r for r in _load() if q in r.get("name", "").lower()]
    if init:
        rows = [r for r in rows if r.get("initial", "").lower() == init]
    return rows

def find_phone(name=None, initial=None, query=None):
    if query:
        q = query.strip().lower()
        return [r for r in _load() if q in r.get("name", "").lower() or q in str(r.get("phone", "")).lower()]
    return search_name(name, initial)

def track_by_phone(phone):
    p = "".join(ch for ch in str(phone or "") if ch.isdigit())
    for r in _load():
        rp = "".join(ch for ch in str(r.get("phone", "")) if ch.isdigit())
        if p and rp and (p == rp or rp.endswith(p) or p.endswith(rp)):
            return {
                "found": True,
                "phone": r.get("phone", ""),
                "name": r.get("name", ""),
                "current_place": r.get("current_place", ""),
                "address": r.get("address", ""),
                "maps_url": f"https://www.google.com/maps/search/?api=1&query={urllib.parse.quote(r.get('current_place') or r.get('address') or '')}"
            }
    return {
        "found": False,
        "phone": phone,
        "note": "Local DB-ல் இல்லை; நேரடி செல் டவர்/GPS டிராக்கிங்கிற்கு அங்கீகரிக்கப்பட்ட API/கருவி தேவை."
    }

def web_photo_links(name):
    q = urllib.parse.quote(f"{name} photo")
    return [f"https://www.google.com/search?tbm=isch&q={q}"]

def format_detail(r):
    return (
        f"பேரு: {r.get('name','')}\n"
        f"வயசு: {r.get('age','')}\n"
        f"போன் நம்பர்: {r.get('phone','')}\n"
        f"முகவரி: {r.get('address','')}\n"
        f"முன்னாடி எங்க இருந்தாங்க: {r.get('past_place','')}\n"
        f"இப்போ எங்க இருக்காங்க: {r.get('current_place','')}\n"
        f"படிப்பு: {r.get('education','')}"
    )

def run_lookup(name, initial=None, pick_index=None, show_detail=False, track_phone=False):
    rows = search_name(name, initial)
    if not rows:
        return {"count": 0, "photos": web_photo_links(name), "matches": []}
    if pick_index is not None and 0 <= pick_index < len(rows):
        chosen = rows[pick_index]
        out = {
            "count": len(rows),
            "selected": chosen,
            "phone": chosen.get("phone", ""),
            "detail": format_detail(chosen) if show_detail else ""
        }
        if track_phone:
            out["location"] = track_by_phone(chosen.get("phone", ""))
        return out
    return {"count": len(rows), "photos": [r.get("photo", "") for r in rows], "matches": rows}

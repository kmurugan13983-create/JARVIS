import json
from pathlib import Path

UI_CFG = Path("data/embedded_ui.json")

DEFAULT_UI = {
    "webview_engine": "Android WebView",
    "map_engine": "Leaflet / WebView Map",
    "world_map_html": """<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
  <style>html, body, #map { height: 100%; margin: 0; }</style>
</head>
<body>
  <div id="map"></div>
  <script>
    var map = L.map('map').setView([20.0, 0.0], 2);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 19,
      attribution: '© OpenStreetMap'
    }).addTo(map);
  </script>
</body>
</html>"""
}

def init_embedded_ui():
    UI_CFG.parent.mkdir(parents=True, exist_ok=True)
    if not UI_CFG.exists():
        UI_CFG.write_text(json.dumps(DEFAULT_UI, ensure_ascii=False, indent=2), encoding="utf-8")
    out_html = Path("data/world_map.html")
    out_html.write_text(DEFAULT_UI["world_map_html"], encoding="utf-8")
    return {"status": "ready", "map_file": str(out_html), "config": str(UI_CFG)}

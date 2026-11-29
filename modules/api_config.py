from pathlib import Path

def check_api_config():
    p = Path.home() / ".jarvis_key"
    try:
        key = p.read_text().strip()
        return p.is_file() and key.startswith("sk-or-v1-") and len(key) == 73
    except (OSError, UnicodeError):
        return False

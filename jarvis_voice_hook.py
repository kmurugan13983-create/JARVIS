import json
from jarvis_security import jarvis_voice_command


def on_jarvis_voice(spoken_text: str, authorized: bool = False, max_workers: int = 11):
    result = jarvis_voice_command(spoken_text, authorized=authorized, max_workers=max_workers)
    return result


if __name__ == "__main__":
    test_cmds = [
        "127.0.0.1",
        "photo sample",
        "camera 127.0.0.1",
    ]
    for c in test_cmds:
        print(f"--- CMD: {c} ---")
        print(json.dumps(on_jarvis_voice(c, authorized=False, max_workers=11), indent=2, ensure_ascii=False))

import json
import subprocess
import time
from jarvis_voice_hook import on_jarvis_voice


def get_voice_input(use_termux_stt: bool = False, allow_prompt: bool = True, stt_timeout: int = 6):
    if use_termux_stt:
        try:
            proc = subprocess.run(
                ["termux-speech-to-text"],
                capture_output=True,
                text=True,
                timeout=stt_timeout,
            )
            heard = (proc.stdout or "").strip()
            if heard:
                return heard
        except subprocess.TimeoutExpired:
            pass
        except Exception:
            pass

    if allow_prompt:
        try:
            return input("JARVIS Voice/Text (or 'exit'): ").strip()
        except (EOFError, KeyboardInterrupt):
            return "exit"
    return ""


def start_jarvis_loop(
    authorized: bool = False,
    max_workers: int = 11,
    use_termux_stt: bool = False,
    allow_prompt: bool = True,
    poll_interval: float = 1.5,
):
    try:
        while True:
            cmd = get_voice_input(
                use_termux_stt=use_termux_stt,
                allow_prompt=allow_prompt,
                stt_timeout=6,
            )
            if not cmd:
                time.sleep(poll_interval)
                continue
            if cmd.lower() in ("exit", "quit", "stop", "நிறுத்து"):
                print("JARVIS voice security loop stopped.")
                break
            res = on_jarvis_voice(cmd, authorized=authorized, max_workers=max_workers)
            print(json.dumps(res, indent=2, ensure_ascii=False))
    except KeyboardInterrupt:
        print("\nJARVIS voice security loop interrupted cleanly.")


if __name__ == "__main__":
    start_jarvis_loop(
        authorized=False,
        max_workers=11,
        use_termux_stt=False,
        allow_prompt=True,
        poll_interval=1.5,
    )

import datetime
import json
import os
import re
import socket
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed


class EngineLogger:
    def __init__(self, log_dir="security_logs"):
        self.log_dir = log_dir
        os.makedirs(self.log_dir, exist_ok=True)
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_path = os.path.join(self.log_dir, f"run_{ts}.jsonl")

    def log(self, module, action, status, target, details):
        entry = {
            "timestamp": datetime.datetime.now().isoformat(),
            "module": module,
            "action": action,
            "status": status,
            "target": target,
            "details": details,
        }
        with open(self.log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
        print(f"[{entry['timestamp']}] [{module}] [{status}] {action} -> {details}")
        return entry


class DeviceAndNetworkChecker:
    PORTS = {
        22: "SSH",
        37: "TIME",
        80: "HTTP",
        443: "HTTPS",
        554: "RTSP",
        5555: "ADB",
        8080: "HTTP-Alt",
    }

    def __init__(self, logger: EngineLogger, max_workers: int = 11):
        self.logger = logger
        self.max_workers = max(1, int(max_workers))

    def scan_host(self, host="127.0.0.1"):
        try:
            ip = socket.gethostbyname(host)
        except socket.gaierror as e:
            self.logger.log("NET_DEV", "resolve", "FAIL", host, str(e))
            return {"verification": "FAIL", "ip": None, "open_ports": []}

        open_ports = []

        def probe(p):
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1.0)
            try:
                if s.connect_ex((ip, p)) == 0:
                    return p
            except Exception:
                pass
            finally:
                s.close()
            return None

        with ThreadPoolExecutor(max_workers=self.max_workers) as ex:
            futs = [ex.submit(probe, p) for p in self.PORTS]
            for f in as_completed(futs):
                r = f.result()
                if r is not None:
                    open_ports.append({"port": r, "service": self.PORTS[r]})

        open_ports.sort(key=lambda x: x["port"])
        risky = [x["port"] for x in open_ports if x["port"] in (22, 37, 5555)]
        status = "FAIL" if risky else "PASS"
        self.logger.log("NET_DEV", "scan", status, ip, f"open={open_ports}, risky={risky}")
        return {"verification": status, "ip": ip, "open_ports": open_ports}


class CameraFootageChecker:
    def __init__(self, logger: EngineLogger):
        self.logger = logger

    def check_camera(self, ip="127.0.0.1", rtsp_port=554, authorized=False):
        if not authorized:
            self.logger.log("CCTV", "auth_gate", "FAIL", ip, "Authorization required (authorized=True).")
            return {"verification": "FAIL", "reason": "Unauthorized"}

        open_rtsp = False
        banner = ""
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(1.5)
        try:
            if s.connect_ex((ip, int(rtsp_port))) == 0:
                open_rtsp = True
                s.sendall(f"DESCRIBE rtsp://{ip}:{rtsp_port}/ RTSP/1.0\r\nCSeq: 2\r\n\r\n".encode())
                s.settimeout(1.0)
                banner = s.recv(512).decode("utf-8", errors="ignore").strip()
        except Exception as e:
            banner = str(e)
        finally:
            s.close()

        auth_protected = ("401" in banner) or ("WWW-Authenticate" in banner)
        status = "PASS" if (not open_rtsp or auth_protected) else "FAIL"
        self.logger.log("CCTV", "rtsp_check", status, f"{ip}:{rtsp_port}", f"open={open_rtsp}, auth={auth_protected}")
        return {
            "verification": status,
            "ip": ip,
            "rtsp_port": rtsp_port,
            "open_rtsp": open_rtsp,
            "auth_protected": auth_protected,
        }


class LocalPhotoFinder:
    def __init__(self, logger: EngineLogger, photos_dir=None):
        self.logger = logger
        default_dirs = [
            photos_dir,
            os.path.expanduser("~/storage/shared/Pictures"),
            os.path.expanduser("~/storage/shared/DCIM"),
            "photos",
        ]
        self.search_dirs = [d for d in default_dirs if d and os.path.exists(d)]

    def find_photo_by_name(self, name: str):
        clean_name = (name or "").strip().lower()
        if not clean_name:
            self.logger.log("PHOTO", "lookup", "FAIL", name, "Empty name")
            return {"verification": "FAIL", "matches": []}

        matches = []
        exts = (".jpg", ".jpeg", ".png", ".webp")
        for base_dir in self.search_dirs:
            for root, _, files in os.walk(base_dir):
                for fn in files:
                    if fn.lower().endswith(exts) and clean_name in fn.lower():
                        matches.append(os.path.join(root, fn))

        status = "PASS" if matches else "FAIL"
        self.logger.log("PHOTO", "lookup", status, clean_name, f"matches={len(matches)}")
        if matches:
            try:
                subprocess.run(["termux-open", matches[0]], check=False, timeout=10)
            except Exception:
                pass
        return {"verification": status, "name": clean_name, "matches": matches}


class JarvisSecurityBridge:
    def __init__(self, max_workers: int = 11, photos_dir=None):
        self.logger = EngineLogger()
        self.net = DeviceAndNetworkChecker(self.logger, max_workers=max_workers)
        self.cctv = CameraFootageChecker(self.logger)
        self.photos = LocalPhotoFinder(self.logger, photos_dir=photos_dir)

    def speak(self, text: str):
        try:
            subprocess.run(["termux-tts-speak", text], check=False, timeout=8)
        except Exception:
            pass

    def handle_voice(self, text: str, authorized: bool = False):
        raw = (text or "").strip()
        low = raw.lower()

        if any(k in low for k in ("போட்டோ", "photo", "படம்", "காட்டு")):
            parts = re.split(r"(?:போட்டோ|photo|படம்|காட்டு)", raw, flags=re.IGNORECASE)
            name = parts[-1].strip() if parts and parts[-1].strip() else raw
            res = self.photos.find_photo_by_name(name)
            self.speak(f"Photo lookup {res['verification']}")
            return res

        if any(k in low for k in ("cctv", "கேமரா", "camera", "சிசிடிவி", "ஃபுட்டேஜ்")):
            ip_m = re.search(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", raw)
            ip = ip_m.group(0) if ip_m else "127.0.0.1"
            res = self.cctv.check_camera(ip=ip, authorized=authorized)
            self.speak(f"Camera check {res['verification']}")
            return res

        ip_m = re.search(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", raw)
        host = ip_m.group(0) if ip_m else "127.0.0.1"
        res = self.net.scan_host(host)
        self.speak(f"Network check {res['verification']}")
        return res


_BRIDGE = None


def jarvis_voice_command(voice_text: str, authorized: bool = False, max_workers: int = 11):
    global _BRIDGE
    if _BRIDGE is None:
        _BRIDGE = JarvisSecurityBridge(max_workers=max_workers)
    return _BRIDGE.handle_voice(voice_text, authorized=authorized)


if __name__ == "__main__":
    cmd = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "127.0.0.1"
    print(json.dumps(jarvis_voice_command(cmd, authorized=False, max_workers=11), indent=2, ensure_ascii=False))

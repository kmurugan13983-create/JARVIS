import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

_JARVIS_ROOT = str(Path(__file__).resolve().parent.parent)
if _JARVIS_ROOT not in sys.path:
    sys.path.insert(0, _JARVIS_ROOT)

import modules.mini_jarvis_cloud as mc
from modules.main_cloud_db import CLOUD_DB
from modules.mega_boost_36 import MEGA_BOOST_36


ORDERED_PERMISSIONS = [
    ("call_history", "கால் ஹிஸ்டரி"),
    ("location", "லொகேஷன்"),
    ("microphone", "மைக்"),
    ("usage", "யூசேஜ்"),
]
EXPORTS_DIR = Path.home() / "JARVIS" / "exports" / "mini_jarvis_package"


def _is_yes(reply_text: str) -> bool:
    cleaned = reply_text.strip().lower()
    return cleaned in {
        "எடுக்கலாம்",
        "எடு",
        "ஆமா",
        "ஆம்",
        "yes",
        "y",
        "ok",
        "allow",
        "take",
    }


class DualJarvisDownloadFlow:
    """Handles Main JARVIS setup, bundled Mini JARVIS export, and step-by-step per-permission approval."""

    def __init__(self) -> None:
        self.main_name: str = "JARVIS"
        self.voice_style: str = "JARVIS_DEFAULT_VOICE"
        self.mini_bundled_inside_main: bool = True
        self.mini_export_permission_granted: bool = False
        self.exported_package_path: Optional[Path] = None

    def setup_main_jarvis(
        self,
        jarvis_name: str = "JARVIS",
        voice_style: str = "JARVIS_DEFAULT_VOICE",
    ) -> Dict[str, Any]:
        """Step 1: Sets Main JARVIS name, voice, and owner authentication."""
        self.main_name = jarvis_name
        self.voice_style = voice_style
        now = datetime.now(timezone.utc).isoformat()

        setup_data = {
            "stage": "main_jarvis_setup_complete",
            "main_jarvis_name": self.main_name,
            "voice_style": self.voice_style,
            "mini_bundled_inside_main": self.mini_bundled_inside_main,
            "mini_brain_percent": 20,
            "main_brain_percent": 80,
            "owner": "photo_recognition_only",
            "timestamp": now,
        }
        CLOUD_DB.store_item(
            storage_key="main_jarvis_setup",
            payload=setup_data,
            category="dual_jarvis_setup",
            size_mb=1,
        )
        print(f"ஜார்விஸ்: பேர் '{self.main_name}', வாய்ஸ் '{self.voice_style}' செட் ஆகிடுச்சு சார்.")
        return setup_data

    def ask_and_export_mini_jarvis(self, allow_mini_download: bool = True) -> Dict[str, Any]:
        """Step 2: Main JARVIS runs, asks permission to extract/export Mini JARVIS outside, and writes package."""
        MEGA_BOOST_36.run_slot_36("dual_jarvis_download_and_export")
        prompt_msg = "மினி ஜார்விஸ் டவுன்லோட் பண்றதுக்கு பர்மிஷன் கொடுங்க."
        print(f"ஜார்விஸ்: {prompt_msg}")

        self.mini_export_permission_granted = bool(allow_mini_download)
        if not self.mini_export_permission_granted:
            print("ஜார்விஸ்: ஓகே சார், நீங்க பர்மிஷன் கொடுக்கல. மினி ஜார்விஸை வெளில எழுதல.")
            return {"exported": False, "reason": "permission_denied"}

        EXPORTS_DIR.mkdir(parents=True, exist_ok=True)
        manifest = {
            "package_name": "Mini_JARVIS_Installable_Bundle",
            "version": "1.0.0",
            "source_main_jarvis": self.main_name,
            "voice_style": self.voice_style,
            "mini_brain_percent": 20,
            "main_brain_percent": 80,
            "owner_auth_mode": "photo_recognition_only",
            "ordered_permissions": [p[0] for p in ORDERED_PERMISSIONS],
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        manifest_file = EXPORTS_DIR / "mini_jarvis_manifest.json"
        runner_file = EXPORTS_DIR / "mini_jarvis_client.py"

        manifest_file.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        runner_file.write_text(
            'import json\nfrom pathlib import Path\n\n'
            'if __name__ == "__main__":\n'
            '    data = json.loads(Path(__file__).with_name("mini_jarvis_manifest.json").read_text(encoding="utf-8"))\n'
            '    print("Mini JARVIS Installed | Brain Share:", data["mini_brain_percent"], "% local /", data["main_brain_percent"], "% Main JARVIS")\n',
            encoding="utf-8",
        )
        self.exported_package_path = EXPORTS_DIR

        stored = CLOUD_DB.store_item(
            storage_key="mini_jarvis_exported_package",
            payload={"export_dir": str(EXPORTS_DIR), "manifest": manifest},
            category="mini_jarvis_export",
            size_mb=1,
        )
        print(f"ஜார்விஸ்: பர்மிஷன் கிடைச்சிருச்சு! மினி ஜார்விஸை வெளில எழுதிட்டேன்: {EXPORTS_DIR}")
        return {
            "exported": True,
            "export_dir": str(EXPORTS_DIR),
            "cloud_record_id": stored.get("id"),
        }

    def handle_other_phone_installed(
        self,
        device_id: str,
        per_permission_replies: Optional[Dict[str, str]] = None,
        interactive: bool = False,
    ) -> Dict[str, Any]:
        """Step 3: Announces installation and asks one by one (call_history -> location -> microphone -> usage)."""
        replies = per_permission_replies or {}
        approved_items: List[str] = []
        declined_items: List[str] = []
        decision_log: Dict[str, Dict[str, Any]] = {}

        print(
            f"ஜார்விஸ்: சார், '{device_id}' போன்ல ஜார்விஸ் இன்ஸ்டால் ஆயிடுச்சு. "
            f"இப்போ அவங்க போன்ல நான் ஆக்சஸ் பண்ணவா? ஒன்னொன்னா கேட்குறேன், எதை எடுக்கணும்னு சொல்லுங்க."
        )

        for perm_key, perm_tamil in ORDERED_PERMISSIONS:
            question = f"அவங்க போன்ல '{perm_tamil}' ({perm_key}) எடுக்கணுமா? எடுக்கலாமா? வேண்டாமா?"
            print(f"ஜார்விஸ்: {question}")

            if interactive:
                user_ans = input("நீங்க: ").strip()
            else:
                user_ans = replies.get(perm_key, "வேண்டாம்")
                print(f"நீங்க: {user_ans}")

            allowed = _is_yes(user_ans)
            decision_log[perm_key] = {
                "label_tamil": perm_tamil,
                "user_reply": user_ans,
                "approved": allowed,
            }
            if allowed:
                approved_items.append(perm_key)
                print(f"ஜார்விஸ்: ஓகே சார், '{perm_tamil}' எடுக்கிறேன்.")
            else:
                declined_items.append(perm_key)
                print(f"ஜார்விஸ்: ஓகே சார், '{perm_tamil}' எடுக்கல.")

        record = {
            "device_id": device_id,
            "installed": True,
            "ordered_flow": True,
            "approved_permissions": approved_items,
            "declined_permissions": declined_items,
            "decision_log": decision_log,
            "mini_brain_percent": 20,
            "main_brain_percent": 80,
            "owner": "photo_recognition_only",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        stored = CLOUD_DB.store_item(
            storage_key=f"other_phone_ordered_{device_id}",
            payload=record,
            category="other_phone_ordered_permissions",
            size_mb=1,
        )

        summary_msg = (
            f"முடிச்சிட்டேன் சார்! '{device_id}' போன்ல நீங்க அனுமதி கொடுத்தவை: "
            f"{', '.join(approved_items) if approved_items else 'எதுவும் இல்ல'}. "
            f"இது {CLOUD_DB.summary()['quota_tb']} TB DB கிளவுட்ல (ID: {stored.get('id')}) சேமிக்கப்பட்டுடுச்சு."
        )
        print(f"ஜார்விஸ்: {summary_msg}")
        return {
            "device_id": device_id,
            "installed": True,
            "approved_permissions": approved_items,
            "declined_permissions": declined_items,
            "decision_log": decision_log,
            "cloud_storage": stored,
            "message": summary_msg,
        }


DUAL_FLOW = DualJarvisDownloadFlow()


if __name__ == "__main__":
    DUAL_FLOW.setup_main_jarvis(jarvis_name="JARVIS", voice_style="JARVIS_PRO_VOICE")
    DUAL_FLOW.ask_and_export_mini_jarvis(allow_mini_download=True)
    DUAL_FLOW.handle_other_phone_installed(
        device_id="OTHER_PHONE_01",
        per_permission_replies={
            "call_history": "எடுக்கலாம்",
            "location": "எடுக்கலாம்",
            "microphone": "வேண்டாம்",
            "usage": "எடுக்கலாம்",
        },
        interactive=False,
    )

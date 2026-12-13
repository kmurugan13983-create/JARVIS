import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "android_app"))

from modules.mobile_assistant import resolve_device_action


class MobileAssistantRoutingTests(unittest.TestCase):
    def test_wifi_routes_to_android_panel(self):
        self.assertEqual(
            resolve_device_action("JARVIS open wifi")["action"],
            "android.settings.panel.action.INTERNET_CONNECTIVITY",
        )

    def test_tamil_camera_command(self):
        self.assertEqual(
            resolve_device_action("கேமரா திற"),
            {
                "action": "android.media.action.STILL_IMAGE_CAMERA",
                "fallback": None,
                "uri": None,
                "response": "கேமரா திறக்கப்பட்டது.",
            },
        )

    def test_youtube_opens_url(self):
        self.assertEqual(
            resolve_device_action("யூடியூப் திற")["uri"],
            "https://www.youtube.com",
        )

    def test_unknown_question_goes_to_ai(self):
        self.assertIsNone(resolve_device_action("இந்தக் கேள்விக்கு பதில் சொல்"))

    def test_settings_intent(self):
        self.assertEqual(
            resolve_device_action("அமைப்புகள் திற")["action"],
            "android.settings.SETTINGS",
        )


if __name__ == "__main__":
    unittest.main()

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "android_app"))

from unittest.mock import patch
from modules.mobile_assistant import resolve_device_action, _expert_prompt, _remember_request


class MobileAssistantRoutingTests(unittest.TestCase):
    def test_wifi_routes_to_android_panel(self):
        self.assertEqual(
            resolve_device_action("JARVIS open wifi")["action"],
            "android.settings.panel.action.INTERNET_CONNECTIVITY",
        )

    def test_tamil_camera_command(self):
        action = resolve_device_action("கேமரா   திற")
        self.assertEqual(action["action"], "android.media.action.STILL_IMAGE_CAMERA")
        self.assertEqual(action["response"], "கேமரா திறக்கப்பட்டது.")

    def test_youtube_uses_native_app_with_web_fallback(self):
        action = resolve_device_action("யூடியூப் திற")
        self.assertEqual(action["package"], "com.google.android.youtube")
        self.assertEqual(action["uri"], "https://www.youtube.com")

    def test_game_launch_is_routed_to_installed_app(self):
        self.assertEqual(
            resolve_device_action("open roblox")["package"],
            "com.roblox.client",
        )

    def test_unknown_question_goes_to_ai(self):
        self.assertIsNone(resolve_device_action("இந்தக் கேள்விக்கு பதில் சொல்"))

    def test_accessibility_settings(self):
        self.assertEqual(
            resolve_device_action("open accessibility")["action"],
            "android.settings.ACCESSIBILITY_SETTINGS",
        )

    def test_maps_launches_native_app(self):
        action = resolve_device_action("open google maps")
        self.assertEqual(action["package"], "com.google.android.apps.maps")

    def test_free_fire_game_package(self):
        action = resolve_device_action("open free fire max")
        self.assertEqual(action["package"], "com.dts.freefiremax")

    def test_general_settings_intent(self):
        self.assertEqual(
            resolve_device_action("அமைப்புகள் திற")["action"],
            "android.settings.SETTINGS",
        )

    def test_hacking_prompt_is_defensive_only(self):
        prompt = _expert_prompt("teach me hacking")
        self.assertIn("legal defensive cybersecurity", prompt)

    def test_gaming_request_uses_gaming_brain(self):
        prompt = _expert_prompt("help me with Roblox gaming")
        self.assertIn("Gaming Super Brain", prompt)

    def test_remember_command_saves_private_knowledge(self):
        with patch("modules.knowledge_brain.learn") as learn:
            topic = _remember_request("நினைவில் வை எனக்கு தமிழ் பிடிக்கும்")
        self.assertEqual(topic, "எனக்கு தமிழ் பிடிக்கும்")
        learn.assert_called_once()


if __name__ == "__main__":
    unittest.main()

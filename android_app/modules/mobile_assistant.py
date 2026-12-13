"""Android-safe command execution and AI fallback for the JARVIS voice app."""
from __future__ import annotations

import re

try:
    from jnius import autoclass
except Exception:
    autoclass = None


DEVICE_ACTIONS = (
    (("wifi", "wi-fi", "வைஃபை", "வைபை", "இணைய அமைப்பு"),
     "android.settings.panel.action.INTERNET_CONNECTIVITY",
     "android.settings.WIFI_SETTINGS", None,
     "Wi-Fi அமைப்புகள் திறக்கப்பட்டன."),
    (("bluetooth", "ப்ளூடூத்", "புளூடூத்"),
     "android.settings.panel.action.BLUETOOTH",
     "android.settings.BLUETOOTH_SETTINGS", None,
     "Bluetooth அமைப்புகள் திறக்கப்பட்டன."),
    (("camera", "கேமரா", "புகைப்படம் எடு"),
     "android.media.action.STILL_IMAGE_CAMERA", None, None,
     "கேமரா திறக்கப்பட்டது."),
    (("youtube", "யூடியூப்"),
     "android.intent.action.VIEW", None, "https://www.youtube.com",
     "YouTube திறக்கப்பட்டது."),
    (("chrome", "browser", "கூகுள்", "பிரவுசர்"),
     "android.intent.action.VIEW", None, "https://www.google.com",
     "Browser திறக்கப்பட்டது."),
    (("display settings", "brightness", "டிஸ்ப்ளே", "திரை அமைப்பு"),
     "android.settings.DISPLAY_SETTINGS", None, None,
     "Display அமைப்புகள் திறக்கப்பட்டன."),
    (("sound settings", "volume settings", "ஒலி அமைப்பு", "சத்தம்"),
     "android.settings.SOUND_SETTINGS", None, None,
     "Sound அமைப்புகள் திறக்கப்பட்டன."),
    (("battery settings", "battery", "பேட்டரி"),
     "android.settings.BATTERY_SAVER_SETTINGS", None, None,
     "Battery அமைப்புகள் திறக்கப்பட்டன."),
    (("location settings", "location", "இருப்பிடம்", "லொகேஷன்"),
     "android.settings.LOCATION_SOURCE_SETTINGS", None, None,
     "Location அமைப்புகள் திறக்கப்பட்டன."),
    (("date settings", "time settings", "தேதி", "நேர அமைப்பு"),
     "android.settings.DATE_SETTINGS", None, None,
     "Date and time அமைப்புகள் திறக்கப்பட்டன."),
    (("settings", "அமைப்புகள்", "செட்டிங்"),
     "android.settings.SETTINGS", None, None,
     "Android அமைப்புகள் திறக்கப்பட்டன."),
)


def resolve_device_action(command):
    """Return a safe, explicit Android intent for supported voice commands."""
    text = re.sub(r"\\s+", " ", str(command or "").strip().lower())
    text = re.sub(r"^(jarvis|ஜார்விஸ்)[, ]*", "", text)
    for aliases, action, fallback, uri, response in DEVICE_ACTIONS:
        if any(alias in text for alias in aliases):
            return {
                "action": action,
                "fallback": fallback,
                "uri": uri,
                "response": response,
            }
    return None


def _launch_android_intent(spec):
    if autoclass is None:
        raise RuntimeError("Android Java bridge is unavailable")
    activity = autoclass("org.kivy.android.PythonActivity").mActivity
    Intent = autoclass("android.content.Intent")
    intent = Intent(spec["action"])
    if spec.get("uri"):
        Uri = autoclass("android.net.Uri")
        intent = Intent(spec["action"], Uri.parse(spec["uri"]))
    intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
    try:
        activity.startActivity(intent)
    except Exception:
        fallback = spec.get("fallback")
        if not fallback:
            raise
        intent = Intent(fallback)
        intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
        activity.startActivity(intent)


def execute_voice_command(command):
    """Execute safe device intents; send all other requests to JARVIS AI."""
    command = str(command or "").strip()
    if not command:
        return {"status": "INVALID_INPUT", "answer": "கட்டளை கிடைக்கவில்லை."}

    action = resolve_device_action(command)
    if action:
        try:
            _launch_android_intent(action)
            return {
                "status": "DEVICE_ACTION_EXECUTED",
                "execution_status": "EXECUTED",
                "answer": action["response"],
                "action": action["action"],
            }
        except Exception as exc:
            return {
                "status": "DEVICE_ACTION_ERROR",
                "execution_status": "FAILED",
                "answer": "Android செயலைத் திறக்க முடியவில்லை: " + str(exc)[:180],
            }

    try:
        from jarvis import chat
        answer = chat(command)
        return {
            "status": "AI_RESPONSE",
            "execution_status": "EXECUTED",
            "answer": str(answer),
        }
    except Exception as exc:
        return {
            "status": "EXECUTION_ERROR",
            "execution_status": "FAILED",
            "answer": "JARVIS AI பிழை: " + str(exc)[:200],
            "error": str(exc)[:250],
        }

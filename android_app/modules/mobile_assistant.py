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
     "android.settings.WIFI_SETTINGS", None, None,
     "Wi-Fi அமைப்புகள் திறக்கப்பட்டன."),
    (("bluetooth", "ப்ளூடூத்", "புளூடூத்"),
     "android.settings.panel.action.BLUETOOTH",
     "android.settings.BLUETOOTH_SETTINGS", None, None,
     "Bluetooth அமைப்புகள் திறக்கப்பட்டன."),
    (("camera", "கேமரா", "புகைப்படம் எடு"),
     "android.media.action.STILL_IMAGE_CAMERA", None, None, None,
     "கேமரா திறக்கப்பட்டது."),
    (("youtube", "யூடியூப்"),
     "android.intent.action.VIEW", None, "https://www.youtube.com",
     "com.google.android.youtube", "YouTube திறக்கப்பட்டது."),
    (("chrome", "browser", "கூகுள்", "பிரவுசர்"),
     "android.intent.action.VIEW", None, "https://www.google.com",
     "com.android.chrome", "Browser திறக்கப்பட்டது."),
    (("maps", "google maps", "மேப்ஸ்", "வரைபடம்"),
     "android.intent.action.VIEW", None, "https://www.google.com/maps",
     "com.google.android.apps.maps", "Google Maps திறக்கப்பட்டது."),
    (("display settings", "brightness", "டிஸ்ப்ளே", "திரை அமைப்பு"),
     "android.settings.DISPLAY_SETTINGS", None, None, None,
     "Display அமைப்புகள் திறக்கப்பட்டன."),
    (("sound settings", "volume settings", "ஒலி அமைப்பு", "சத்தம்"),
     "android.settings.SOUND_SETTINGS", None, None, None,
     "Sound அமைப்புகள் திறக்கப்பட்டன."),
    (("battery settings", "battery", "பேட்டரி"),
     "android.settings.BATTERY_SAVER_SETTINGS", None, None, None,
     "Battery அமைப்புகள் திறக்கப்பட்டன."),
    (("location settings", "location", "இருப்பிடம்", "லொகேஷன்"),
     "android.settings.LOCATION_SOURCE_SETTINGS", None, None, None,
     "Location அமைப்புகள் திறக்கப்பட்டன."),
    (("date settings", "time settings", "தேதி", "நேர அமைப்பு"),
     "android.settings.DATE_SETTINGS", None, None, None,
     "Date and time அமைப்புகள் திறக்கப்பட்டன."),
    (("accessibility", "அணுகல்தன்மை"),
     "android.settings.ACCESSIBILITY_SETTINGS", None, None, None,
     "Accessibility அமைப்புகள் திறக்கப்பட்டன."),
    (("settings", "அமைப்புகள்", "செட்டிங்"),
     "android.settings.SETTINGS", None, None, None,
     "Android அமைப்புகள் திறக்கப்பட்டன."),
)

GAME_PACKAGES = (
    (("roblox", "ரோப்லாக்ஸ்"), "com.roblox.client", "Roblox"),
    (("minecraft", "மைன்கிராஃப்ட்"), "com.mojang.minecraftpe", "Minecraft"),
    (("bgmi", "பிஜிஎம்ஐ"), "com.pubg.imobile", "BGMI"),
    (("free fire max", "free fire", "ஃப்ரீ ஃபயர்"), "com.dts.freefiremax", "Free Fire MAX"),
    (("call of duty", "cod mobile", "கால் ஆஃப் டியூட்டி"),
     "com.activision.callofduty.shooter", "Call of Duty Mobile"),
    (("clash of clans", "கிளாஷ் ஆஃப் கிளான்ஸ்"),
     "com.supercell.clashofclans", "Clash of Clans"),
)


def resolve_device_action(command):
    """Return a safe Android intent or app launch for a voice command."""
    text = re.sub(r"\s+", " ", str(command or "").strip().lower())
    text = re.sub(r"^(jarvis|ஜார்விஸ்)[, ]*", "", text)
    for aliases, action, fallback, uri, package, response in DEVICE_ACTIONS:
        if any(alias in text for alias in aliases):
            return {
                "action": action,
                "fallback": fallback,
                "uri": uri,
                "package": package,
                "response": response,
            }
    for aliases, package, name in GAME_PACKAGES:
        if any(alias in text for alias in aliases):
            return {
                "package": package,
                "uri": None,
                "response": name + " திறக்கப்படுகிறது.",
            }
    return None


def _launch_android_intent(spec):
    if autoclass is None:
        raise RuntimeError("Android Java bridge is unavailable")
    activity = autoclass("org.kivy.android.PythonActivity").mActivity

    package = spec.get("package")
    if package:
        intent = activity.getPackageManager().getLaunchIntentForPackage(package)
        if intent is not None:
            activity.startActivity(intent)
            return
        if not spec.get("uri"):
            raise RuntimeError("Requested app is not installed: " + package)

    Intent = autoclass("android.content.Intent")
    intent = Intent(spec.get("action") or Intent.ACTION_VIEW)
    if spec.get("uri"):
        Uri = autoclass("android.net.Uri")
        intent = Intent(spec.get("action") or Intent.ACTION_VIEW,
                        Uri.parse(spec["uri"]))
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


def _remember_request(command):
    low = command.lower()
    markers = (
        "remember that", "remember", "நினைவில் வைத்துக்கொள்",
        "நினைவில் வச்சுக்கோ", "நினைவில் வை", "மறக்காதே",
    )
    for marker in markers:
        position = low.find(marker)
        if position >= 0:
            topic = command[position + len(marker):].strip(" .,:;-")
            if topic:
                from .knowledge_brain import learn
                learn(topic, "நீங்கள் நினைவில் வைக்கச் சொன்னது: " + topic)
                return topic
    return None


def _expert_prompt(command):
    low = command.lower()
    if any(x in low for x in ("gaming", "game", "roblox", "விளையாட்டு", "கேம்")):
        return "Act as JARVIS Gaming Super Brain. Give practical game guidance in the user's language. Request: " + command
    if any(x in low for x in ("youtube", "யூடியூப்", "shorts", "thumbnail")):
        return "Act as JARVIS YouTube Creator. Produce usable ideas, scripts and SEO in the user's language. Request: " + command
    if any(x in low for x in ("python", "program", "code", "coding", "ப்ரோகிராம்", "கோடு")):
        return "Act as JARVIS Programming Expert. Give safe, tested, complete steps and preserve existing files. Request: " + command
    if any(x in low for x in ("hacking", "hack", "ஹேக்கிங்")):
        return "Act only as a legal defensive cybersecurity tutor. Do not facilitate unauthorized access. Request: " + command
    if any(x in low for x in ("track someone", "track phone", "யாரையாவது கண்காணி", "போனை ட்ராக்")):
        return "Explain consent-based location sharing only. Never claim to secretly track a person or device. Request: " + command
    return command


def execute_voice_command(command):
    """Execute safe Android actions and route other voice requests to JARVIS."""
    command = str(command or "").strip()
    if not command:
        return {"status": "INVALID_INPUT", "answer": "கட்டளை கிடைக்கவில்லை."}

    low = command.lower()
    if any(x in low for x in ("jarvis status", "system status", "நிலைமை", "ஜார்விஸ் நிலை")):
        try:
            from .legendary_brain import LegendaryBrain
            from .knowledge_brain import knowledge_count
            from jarvis import chat
            status = LegendaryBrain(chat).status()
            return {
                "status": "STATUS_READY",
                "execution_status": "EXECUTED",
                "answer": "JARVIS இயங்குகிறது. நினைவுப் பதிவுகள்: {}. Offline அறிவுப் பதிவுகள்: {}.".format(
                    status["memory_records"], knowledge_count()
                ),
            }
        except Exception as exc:
            return {"status": "STATUS_ERROR", "answer": "நிலை அறிக்கை கிடைக்கவில்லை: " + str(exc)[:150]}

    remembered = _remember_request(command)
    if remembered:
        return {
            "status": "MEMORY_SAVED",
            "execution_status": "EXECUTED",
            "answer": "சரி சார். இதை JARVIS நினைவகத்தில் சேமித்துவிட்டேன்: " + remembered,
        }

    action = resolve_device_action(command)
    if action:
        try:
            _launch_android_intent(action)
            return {
                "status": "DEVICE_ACTION_EXECUTED",
                "execution_status": "EXECUTED",
                "answer": action["response"],
                "action": action.get("action", "LAUNCH_APP"),
            }
        except Exception as exc:
            return {
                "status": "DEVICE_ACTION_ERROR",
                "execution_status": "FAILED",
                "answer": "Android செயலைத் திறக்க முடியவில்லை: " + str(exc)[:180],
            }

    try:
        from .legendary_brain import LegendaryBrain
        from jarvis import chat
        answer = LegendaryBrain(chat).ask(_expert_prompt(command))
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

"""Single Android entry point for the JARVIS Main Core.

This module joins the Android-packaged Main Brain, 37-feature registry,
Master Knowledge Engine, AI/chat adapter, and native voice/security boundary.
Registry entries describe capabilities; they are not proof that every
hardware/cloud action is implemented or authorized.
"""
from pathlib import Path
import json
import time

APP_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = APP_ROOT / "data"
AUDIT_FILE = DATA_DIR / "core_audit.jsonl"


def _audit(event, details=None):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    record = {
        "timestamp": int(time.time()),
        "event": str(event),
        "details": details or {},
    }
    try:
        with AUDIT_FILE.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(record, ensure_ascii=False) + "\n")
    except OSError:
        pass


def core_status():
    """Return a truthful integration/availability report without executing actions."""
    checks = {}
    errors = {}
    modules = (
        "master_brain",
        "master_control_brain",
        "master_feature_registry",
        "master_knowledge_engine",
        "main_intelligent_brain",
        "knowledge_brain",
        "voice_control",
        "voice_profiles",
    )
    for name in modules:
        try:
            __import__("modules." + name, fromlist=["*"])
            checks[name] = True
        except Exception as exc:
            checks[name] = False
            errors[name] = type(exc).__name__ + ": " + str(exc)[:180]

    try:
        from modules.master_feature_registry import feature_count
        registry_count = feature_count()
    except Exception:
        registry_count = 0

    try:
        from modules.master_control_brain import control_status
        control = control_status()
    except Exception as exc:
        control = {"error": type(exc).__name__ + ": " + str(exc)[:180]}

    return {
        "core": "JARVIS MAIN CORE",
        "integration": "ANDROID_APP_ENTRYPOINT",
        "module_checks": checks,
        "registry_feature_count": registry_count,
        "control": control,
        "errors": errors,
    }


def process_command(command):
    """Route app text and voice commands through the same Main Brain entry."""
    command = str(command or "").strip()
    if not command:
        return {"status": "INVALID_INPUT", "answer": "கட்டளை கிடைக்கவில்லை."}

    _audit("command_received", {"length": len(command)})
    try:
        # Main Intelligence Brain resolves the feature intent first.
        from modules.main_intelligent_brain import process_command as think_command
        from modules.master_brain import execute_voice_command

        intelligence = think_command(command, context={"platform": "android"})
        result = execute_voice_command(command)
        if not isinstance(result, dict):
            result = {"status": "SUCCESS", "answer": str(result)}
        result["intelligence"] = intelligence
        result["core"] = "JARVIS MAIN CORE"
        _audit("command_completed", {
            "status": result.get("status", "UNKNOWN"),
            "feature": intelligence.get("feature") if isinstance(intelligence, dict) else None,
            "route": result.get("route", {}),
        })
        return result
    except Exception as exc:
        _audit("command_failed", {"error": type(exc).__name__})
        return {
            "status": "EXECUTION_ERROR",
            "answer": "JARVIS Main Core பிழை: "
                      + type(exc).__name__ + ": " + str(exc)[:200],
        }


def answer_text(question):
    """Use packaged local knowledge before the existing Main Core command route."""
    question = str(question or "").strip()
    if not question:
        return "சார், உங்கள் கேள்வியைச் சொல்லுங்கள்."

    # Local Knowledge must be checked by the text-chat path first.
    # This is deliberately local-only: do not call AI or Internet Search here.
    try:
        from modules.master_knowledge_engine import local_answer
        local = local_answer(question)
        if local:
            answer, source, confidence = local
            return (
                str(answer)
                + "\\n\\n[Knowledge Source: " + str(source)
                + " | Confidence: " + str(confidence) + "]"
            )
    except Exception as exc:
        _audit("local_knowledge_error", {"error": type(exc).__name__})

    # Preserve the existing Main Core behavior when local knowledge has no match.
    result = process_command(question)
    return str(result.get("answer") or result.get("message")
               or result.get("error") or "JARVIS பதில் கிடைக்கவில்லை.")

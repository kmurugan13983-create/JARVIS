"""Android app bridge to the integrated JARVIS master brain and module set."""
from pathlib import Path

MODULE_DIR = Path(__file__).resolve().parent


def module_inventory():
    """Return bundled JARVIS Python modules without importing side-effectful code."""
    return sorted(
        path.stem for path in MODULE_DIR.glob("*.py")
        if path.name != "__init__.py"
    )


def feature_inventory():
    from modules.master_feature_registry import list_features
    return list_features()


def execute(command):
    """Single execution entry point shared by text chat and voice commands."""
    # Propagate app-private provider credentials to legacy JARVIS modules.
    import os
    import jarvis
    if jarvis.config.get("gemini_api_key"):
        os.environ["GEMINI_API_KEY"] = str(jarvis.config["gemini_api_key"])
    if jarvis.config.get("api_key"):
        os.environ["OPENROUTER_API_KEY"] = str(jarvis.config["api_key"])
    from modules.master_brain import execute_voice_command
    result = execute_voice_command(command)
    if not isinstance(result, dict):
        result = {"status": "UNEXPECTED_RESULT", "answer": str(result)}
    result["integration"] = {
        "module_source_count": len(module_inventory()),
        "feature_registry_count": len(feature_inventory()),
        "master_brain": "CONNECTED",
    }
    return result

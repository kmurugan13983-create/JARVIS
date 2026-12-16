"""JARVIS Master Knowledge Engine - safe local adapters and AI fallback."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def _tokens(text):
    return set(re.findall(r"[a-z0-9_]+|[\u0B80-\u0BFF]+",
                          str(text or "").lower()))


def _read_json(path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return default


def _master_records(question):
    records = _read_json(DATA / "jarvis_knowledge.json", [])
    if isinstance(records, dict):
        records = [records]
    if not isinstance(records, list):
        return None

    q = str(question).strip().lower()
    qt = _tokens(q)
    best = None
    best_score = 0

    for item in records:
        if not isinstance(item, dict):
            continue
        topic = str(item.get("topic", "")).strip()
        info = str(item.get("information", "")).strip()
        if not topic or not info:
            continue
        t = topic.lower()
        tt = _tokens(t)
        if t in q or q in t:
            return info, "Master Knowledge", "HIGH"
        overlap = len(qt & tt)
        if len(qt) >= 2 and overlap >= 2 and overlap > best_score:
            best = info
            best_score = overlap

    if best:
        return best, "Master Knowledge", "MEDIUM"
    return None



def _gaming_knowledge(question):
    q = str(question or "").strip().lower()

    triggers = (
        "game", "gaming", "fps", "lag", "player", "shoot",
        "battle", "roblox", "godot", "unity",
        "கேம்", "கேமிங்", "விளையாட்டு", "பிளேயர்"
    )
    if not any(word in q for word in triggers):
        return None

    section_terms = {
        "core_loop_and_pacing": (
            "core loop", "game loop", "pacing", "progression", "reward", "retention"
        ),
        "performance_and_network": (
            "performance", "fps", "frame time", "frametime",
            "lag", "latency", "ping", "jitter", "input lag",
            "network", "stutter", "தாமதம்", "லேக்"
        ),
        "systems_balance_and_meta": (
            "balance", "counter-pick", "counter pick",
            "meta", "economy", "snowball"
        ),
        "level_and_encounter_design": (
            "level design", "map design", "sightline",
            "cover", "choke", "flank", "encounter"
        ),
        "architecture_and_loop": (
            "fsm", "finite state", "state machine", "state stack",
            "architecture", "create a game", "game creation",
            "game development", "develop a game", "build a game",
            "godot", "unity", "கேம் உருவாக்க"
        ),
        "physics_and_collision": (
            "physics", "collision", "collider", "corner snag",
            "broad-phase", "broad phase", "narrow-phase", "narrow phase"
        ),
        "ai_and_navigation": (
            "npc", "enemy ai", "pathfinding", "navmesh",
            "a*", "steering", "behavior tree", "navigation"
        ),
        "optimization_and_reliability": (
            "optimization", "optimize", "object pooling",
            "garbage collection", "save data", "schema",
            "reproducible", "debugging"
        ),
        "mechanics_and_execution": (
            "gameplay", "combat", "startup frames",
            "recovery frames", "spacing", "strafing", "whiff", "attack"
        ),
        "awareness_and_reading": (
            "minimap", "wind-up", "wind up", "audio cues",
            "enemy pattern", "cooldown", "ammo", "objective timer"
        ),
        "decision_and_resource_control": (
            "decision", "resource", "risk-reward", "risk reward",
            "high-percentage", "strategy", "cooldown management"
        ),
        "automation_and_control_principles": (
            "automation", "manual override", "kill-switch",
            "kill switch", "debounce", "safe fallback", "control principles"
        ),
    }

    matched_sections = {
        section
        for section, terms in section_terms.items()
        if any(term in q for term in terms)
    }

    # No relevant category means no gaming answer.
    if not matched_sections:
        return None

    try:
        from modules.legend_knowledge_hub import get_legend_knowledge
        knowledge = get_legend_knowledge("all")
    except Exception:
        return None

    qt = _tokens(q)
    ranked = []

    for pillar, data in knowledge.items():
        if not isinstance(data, dict):
            continue

        for section, tips in data.items():
            if section not in matched_sections or not isinstance(tips, list):
                continue

            for tip in tips:
                tip_text = str(tip).strip()
                if tip_text:
                    score = len(qt & _tokens(tip_text))
                    ranked.append((score, tip_text))

    ranked.sort(key=lambda item: item[0], reverse=True)
    selected = [tip for _, tip in ranked[:3]]

    if not selected:
        return None

    return (
        "\n".join("- " + tip for tip in selected),
        "Legend Gaming Knowledge Hub",
        "MEDIUM"
    )

def local_answer(question):
    # Preserve existing offline knowledge behavior.
    try:
        from modules.knowledge_brain import offline_answer
        result = offline_answer(question)
        if result:
            return result, "Offline Knowledge", "MEDIUM"
    except Exception:
        pass

    result = _master_records(question)
    if result:
        return result

    result = _gaming_knowledge(question)
    if result:
        return result

    return None


def answer_question(question, offline, ai_function, save_function,
                    search_function):
    question = str(question or "").strip()
    if not question:
        return "சார், உங்கள் கேள்வியைச் சொல்லுங்கள்."

    try:
        local = local_answer(question)
        if local:
            answer, source, confidence = local
            return (
                answer
                + "\n\n[Knowledge Source: " + source
                + " | Confidence: " + confidence + "]"
            )
    except Exception as exc:
        print("Master Knowledge local error:", str(exc)[:200])

    if offline:
        return (
            "சார், இந்தக் கேள்விக்கான பதில் Local Knowledge-ல் இல்லை. "
            "Internet AI பயன்படுத்த Offline Mode-ஐ OFF செய்யுங்கள்."
        )

    try:
        answer = ai_function(question)
        if answer and not answer.startswith((
            "Gemini Error:", "OpenRouter Error:",
            "No available", "Offline Mode"
        )):
            try:
                save_function(question, answer)
            except Exception as exc:
                print("Chat history save error:", str(exc)[:150])
            return answer + "\n\n[Knowledge Source: AI Provider]"
    except Exception as exc:
        print("Master Knowledge AI error:", str(exc)[:200])

    try:
        findings = search_function(question)
        if findings and not findings.startswith((
            "Search Error:", "No search results"
        )):
            return (
                "சார், AI தற்போது கிடைக்கவில்லை. "
                "இணையத் தேடல் முடிவுகள் இதோ:\n"
                + findings
                + "\n[Source: Search result titles; article content not verified]"
            )
    except Exception as exc:
        print("Master Knowledge search error:", str(exc)[:200])

    return (
        "மன்னிக்கவும் சார். Local Knowledge, AI மற்றும் "
        "Internet Search மூன்றிலும் பதில் கிடைக்கவில்லை."
    )

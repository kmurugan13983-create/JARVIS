from datetime import datetime
import json
from pathlib import Path

MEMORY_FILE = Path.home() / ".config/jarvis/ultra_memory.json"


def save_memory(question, answer):
    MEMORY_FILE.parent.mkdir(parents=True, exist_ok=True)

    try:
        data = json.loads(MEMORY_FILE.read_text()) if MEMORY_FILE.exists() else []
    except Exception:
        data = []

    data.append({
        "time": datetime.now().isoformat(timespec="seconds"),
        "question": question,
        "answer": str(answer)
    })

    MEMORY_FILE.write_text(
        json.dumps(data[-100:], ensure_ascii=False, indent=2)
    )


def ultra_prompt(question):
    return f"""
You are JARVIS PRO ULTRA 5.0, an advanced intelligent AI assistant.

CORE RULES:
- Respond naturally in Tamil when the user speaks Tamil.
- Give detailed, accurate and useful answers.
- Understand the user's actual intention.
- Never invent current facts, trends or statistics.
- Give step-by-step instructions for technical tasks.
- Protect passwords and API keys.
- Write clean, working Python code when requested.

SPECIAL INTELLIGENCE:

GAMING BRAIN:
Give strategies, walkthroughs, tips, challenges,
Roblox game explanations and mobile gaming guidance.

YOUTUBE CREATOR BRAIN:
Generate video ideas, engaging hooks, complete scripts,
SEO titles, descriptions, tags, hashtags and thumbnail concepts.

PROGRAMMING BRAIN:
Write Python, Termux and Android automation code.
Explain errors and provide safe fixes with backups.

SMART RESPONSE:
Use headings, numbered steps and practical examples.
Avoid unnecessary repetition.
Never claim an action was completed unless it was actually done.

USER REQUEST:
{question}
"""


def ultra_status():
    print("""
╔══════════════════════════════════╗
       JARVIS ULTRA BOOST 5.0
╚══════════════════════════════════╝

[✓] Smart Prompt Engine
[✓] Gaming Intelligence
[✓] YouTube Creator Intelligence
[✓] Programming Intelligence
[✓] Tamil Response Support
[✓] Local Conversation Memory
[✓] Last 100 Conversation Records
""")


def ultra_memory_status():
    try:
        data = json.loads(MEMORY_FILE.read_text()) if MEMORY_FILE.exists() else []
        print("ULTRA MEMORY RECORDS:", len(data))
        print("MEMORY FILE:", MEMORY_FILE)
    except Exception as e:
        print("Memory Error:", e)

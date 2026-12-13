import json
import random
from pathlib import Path

# Keep learned knowledge inside the app's private writable storage.
DB = Path.home() / ".config" / "jarvis" / "knowledge.json"
DB.parent.mkdir(parents=True, exist_ok=True)

DEFAULTS = {
    "வணக்கம்": [
        "வணக்கம் சார்! நான் JARVIS. உங்களுக்கு என்ன உதவி வேண்டும்?",
        "Hello Sir! JARVIS தயாராக இருக்கிறேன்.",
        "சார், உங்களுக்காக எப்போதும் தயாராக இருக்கிறேன்!"
    ],
    "hello": [
        "Hello Sir! How can I help you?",
        "Greetings Sir! JARVIS is ready.",
        "Hello! What can I do for you today?"
    ],
    "உன் பெயர் என்ன": [
        "என் பெயர் JARVIS. உங்கள் AI Assistant.",
        "நான் JARVIS PRO ULTRA சார்."
    ],
    "who are you": [
        "I am JARVIS, your personal AI assistant.",
        "I am JARVIS PRO ULTRA, ready to assist you."
    ],
    "நன்றி": [
        "உங்களுக்கு உதவுவதில் மகிழ்ச்சி சார்!",
        "எப்போதும் வரவேற்கிறேன் சார்!"
    ],
    "thank you": [
        "You're welcome, Sir!",
        "Always happy to help!"
    ],
    "bye": [
        "Goodbye Sir! மீண்டும் சந்திப்போம்.",
        "JARVIS signing off. Take care Sir!"
    ],
    "நீ எப்படி இருக்கிறாய்": [
        "நான் நன்றாக இருக்கிறேன் சார்! உங்களுக்கு எப்படி உதவலாம்?",
        "அருமையாக இயங்கிக் கொண்டிருக்கிறேன் சார்!"
    ]
}

def load_db():
    try:
        return json.loads(DB.read_text(encoding="utf-8"))
    except Exception:
        return {}

def save_db(data):
    DB.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

def offline_answer(question):
    q = question.strip().lower()
    db = load_db()

    for key, answers in DEFAULTS.items():
        if key in q or q == key:
            return random.choice(answers)

    for key, answers in db.items():
        if key in q or q == key:
            if isinstance(answers, list) and answers:
                return random.choice(answers)

    return None

def learn(question, answer):
    if not question.strip() or not answer.strip():
        return

    db = load_db()
    key = question.strip().lower()
    answers = db.setdefault(key, [])

    if answer not in answers:
        answers.append(answer)

    save_db(db)

def knowledge_count():
    return len(DEFAULTS) + len(load_db())

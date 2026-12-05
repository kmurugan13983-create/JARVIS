import json
import os
import random
import time
from pathlib import Path
from datetime import datetime

BASE = Path.home() / ".config/jarvis"
MEMORY = BASE / "legendary_memory.json"
BASE.mkdir(parents=True, exist_ok=True)


class LegendaryBrain:

    def __init__(self, chat_function):
        self.chat = chat_function
        self.history = self.load_memory()

    def load_memory(self):
        try:
            return json.loads(MEMORY.read_text(encoding="utf-8"))
        except Exception:
            return []

    def save_memory(self, question, answer):
        self.history.append({
            "time": datetime.now().isoformat(),
            "question": question,
            "answer": str(answer)
        })

        self.history = self.history[-200:]

        temp = MEMORY.with_suffix(".tmp")
        temp.write_text(
            json.dumps(self.history, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )
        temp.replace(MEMORY)

    def ask(self, question):
        if not question.strip():
            return "தயவுசெய்து கேள்வியை உள்ளிடுங்கள்."

        prompt = f"""
You are JARVIS INFINITY X, a world-class intelligent AI assistant.

PERSONALITY:
Professional, intelligent, friendly, accurate and powerful.

LANGUAGE:
Reply in natural Tamil when the user speaks Tamil.
Support English and multilingual conversations.

INTELLIGENCE MODULES:

1. GENERAL AI
Explain complex subjects clearly.
Give accurate and useful answers.

2. PROGRAMMING
Python, Termux, Linux, Android and debugging.
Provide complete working code.
Always recommend backups before modifying files.

3. GAMING LEGEND
Roblox, mobile gaming, strategies,
walkthroughs, challenges and gaming tips.

4. YOUTUBE EMPIRE
Generate 10 video ideas when requested.
Create complete scripts, SEO titles,
descriptions, tags, hashtags and thumbnails.

5. ANDROID MASTER
Explain safe Android automation.
Never execute destructive commands without permission.

6. SMART REASONING
Understand context.
Avoid repetition.
Explain limitations honestly.
Never invent current information.

7. MEMORY
Use conversation context provided below.
Do not pretend to remember unavailable information.

PREVIOUS CONVERSATION CONTEXT:
{json.dumps(self.history[-8:], ensure_ascii=False)}

CURRENT USER REQUEST:
{question}
"""

        try:
            answer = self.chat(prompt)
            self.save_memory(question, answer)
            return answer
        except Exception as error:
            return f"AI Error: {error}"

    def status(self):
        return {
            "name": "JARVIS INFINITY X",
            "version": "LEGENDARY 1.0",
            "memory_records": len(self.history),
            "memory_file": str(MEMORY),
            "status": "READY"
        }

    def clear_memory(self):
        self.history = []
        MEMORY.write_text("[]", encoding="utf-8")
        return "Memory cleared."


def legendary_menu(chat_function):
    brain = LegendaryBrain(chat_function)

    while True:
        print("""
╔══════════════════════════════════════╗
          JARVIS INFINITY X
             LEGENDARY
╚══════════════════════════════════════╝

1. Super AI Chat
2. Gaming Legend
3. YouTube Empire
4. Programming Expert
5. AI Status
6. Memory Status
7. Back to Main Menu
""")

        choice = input("INFINITY >> ").strip()

        if choice == "7":
            break

        elif choice == "5":
            print(json.dumps(
                brain.status(),
                indent=2,
                ensure_ascii=False
            ))

        elif choice == "6":
            print("Memory Records:", len(brain.history))
            print("Memory File:", MEMORY)

        elif choice in ("1", "2", "3", "4"):
            prompts = {
                "1": "Act as an advanced general AI assistant: ",
                "2": "Act as a professional gaming expert: ",
                "3": "Act as a professional YouTube creator: ",
                "4": "Act as an expert programmer: "
            }

            question = input("You: ").strip()

            if question.lower() in ("exit", "quit"):
                continue

            if question:
                print("\nJARVIS:", brain.ask(
                    prompts[choice] + question
                ))

        else:
            print("Invalid option.")

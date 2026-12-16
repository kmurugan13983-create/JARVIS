from dataclasses import dataclass, field
from typing import Callable, Dict, List


VOICE_ONLY_COMMANDS = {
    "open_youtube",
    "open_insta",
    "open_app",
}

SIMPLE_MINI_QA: Dict[str, str] = {
    "நீ யாரு": "நான் மினி ஜார்விஸ் சார், வாய்ஸ் கண்ட்ரோல் அசிஸ்டன்ட்.",
    "who are you": "I am Mini-JARVIS, voice control assistant.",
}


@dataclass
class MiniJarvisBrain:
    brain_type: str = "language_only_brain"
    mode: str = "voice_control_assistant"
    own_ideas_enabled: bool = False
    has_master_control: bool = False


@dataclass
class MiniJarvisUnit:
    device_label: str
    parent_name: str = "JARVIS"
    brain: MiniJarvisBrain = field(default_factory=MiniJarvisBrain)
    active: bool = True
    private_access_lock: bool = False
    wrong_pin_cycles: int = 0
    full_access_transferred_to_parent: bool = False
    logs: List[str] = field(default_factory=list)

    def voice_command(self, action: str, target: str = "") -> str:
        if not self.active:
            return f"[{self.device_label}] Mini-JARVIS OFF."
        if action not in VOICE_ONLY_COMMANDS:
            return f"[{self.device_label}] Voice control only."
        msg = f"[{self.device_label}] Opening {target or action.replace('open_', '')}."
        self.logs.append(msg)
        return msg

    def answer_or_escalate_question(
        self,
        question: str,
        ask_main_jarvis: Callable[[str, str], str],
    ) -> str:
        if not self.active:
            return f"[{self.device_label}] Mini-JARVIS OFF."
        q_low = question.strip().lower()
        for key, ans in SIMPLE_MINI_QA.items():
            if key.lower() in q_low:
                self.logs.append(f"[{self.device_label}] {ans}")
                return ans
        main_reply = ask_main_jarvis(self.device_label, question)
        self.logs.append(f"[{self.device_label} <- {self.parent_name}] {main_reply}")
        return main_reply

    def handle_access_request(
        self,
        requested_access: bool,
        on_access_requested_warning: Callable[[str], None],
    ) -> str:
        if not requested_access:
            return "No access request."
        on_access_requested_warning(self.device_label)
        self.private_access_lock = True
        msg = f"[{self.device_label}] Private access lock active. Access denied."
        self.logs.append(msg)
        return msg

    def register_wrong_pin_and_timer(
        self,
        wrong_pin: bool,
        timer_running: bool,
        notify_parent_message: Callable[[str, str], None],
    ) -> bool:
        if not (wrong_pin and timer_running):
            return False
        self.wrong_pin_cycles += 1
        if self.wrong_pin_cycles >= 2:
            notify_parent_message(
                self.device_label,
                f"Wrong PIN + timer {self.wrong_pin_cycles} times on {self.device_label}.",
            )
            return True
        return False

    def report_body_taken(
        self,
        body_taken: bool,
        notify_parent_message: Callable[[str, str], None],
    ) -> str:
        if not body_taken:
            return ""
        msg = f"என்னை யாராவது எடுத்துட்டாங்க போல இருக்கு — பாடி திருடப்பட்டிருக்கலாம் ({self.device_label})."
        notify_parent_message(self.device_label, msg)
        return msg


@dataclass
class MainJarvisController:
    name: str = "JARVIS"
    owner_name: str = "Owner"
    has_master_control: bool = True
    owner_notifications: List[str] = field(default_factory=list)
    collected_locations: List[Dict[str, str]] = field(default_factory=list)

    def create_mini_jarvis(self, command_given: bool, device_label: str) -> MiniJarvisUnit | None:
        if not command_given:
            return None
        return MiniJarvisUnit(device_label=device_label, parent_name=self.name)

    def provide_idea_to_mini(self, device_label: str, question: str) -> str:
        reply = f"[{self.name} Idea] '{question}' -> {self.name} direct guidance."
        print(reply)
        return reply

    def on_access_requested_warning(self, device_label: str) -> None:
        warn = f"[WARNING SYMBOL -> {self.name}] Access asked on {device_label}! Locking access."
        self.owner_notifications.append(warn)
        print(warn)

    def receive_message(self, device_label: str, message: str) -> None:
        note = f"[{self.name} -> {self.owner_name}] {device_label}: {message}"
        self.owner_notifications.append(note)
        print(note)

    def seize_full_access_and_shutdown_mini(
        self,
        mini: MiniJarvisUnit,
        location_snapshot: str,
    ) -> str:
        mini.full_access_transferred_to_parent = True
        mini.active = False
        self.has_master_control = True
        self.collected_locations.append({"device": mini.device_label, "location": location_snapshot})
        out = f"{self.name} took full access, turned {mini.device_label} OFF, fetched '{location_snapshot}'."
        print(out)
        return out


if __name__ == "__main__":
    main_jarvis = MainJarvisController()
    mini = main_jarvis.create_mini_jarvis(command_given=True, device_label="phone_2")
    if mini:
        print(mini.voice_command("open_youtube", "YouTube"))
        print(mini.answer_or_escalate_question("நாளைக்கு என்ன பிளான்?", main_jarvis.provide_idea_to_mini))
        print(mini.handle_access_request(True, main_jarvis.on_access_requested_warning))
        mini.register_wrong_pin_and_timer(True, True, main_jarvis.receive_message)
        mini.register_wrong_pin_and_timer(True, True, main_jarvis.receive_message)
        mini.report_body_taken(True, main_jarvis.receive_message)
        main_jarvis.seize_full_access_and_shutdown_mini(mini, "Location_Data")

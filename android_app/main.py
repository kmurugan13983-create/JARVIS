import os
import sys
import threading
from pathlib import Path

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.switch import Switch
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))


class JARVIS(App):

    def build(self):
        self.title = "JARVIS"
        # Voice assistant starts automatically when the app opens.
        self.power = True
        self.busy = False

        root = BoxLayout(
            orientation="vertical",
            padding=dp(24),
            spacing=dp(18)
        )

        root.add_widget(Label(
            text="[b]JARVIS[/b]",
            markup=True,
            font_size="28sp",
            size_hint_y=None,
            height=dp(75)
        ))

        self.status = Label(
            text="வணக்கம் சார்! JARVIS தயாராக உள்ளது.",
            font_size="18sp"
        )
        root.add_widget(self.status)

        row = BoxLayout(
            size_hint_y=None,
            height=dp(60)
        )
        row.add_widget(Label(
            text="JARVIS POWER",
            font_size="20sp"
        ))

        self.power_switch = Switch(active=True)
        self.power_switch.bind(active=self.power_change)
        row.add_widget(self.power_switch)
        root.add_widget(row)

        self.listen_button = Button(
            text="🎤  TAP TO SPEAK",
            font_size="22sp",
            size_hint_y=None,
            height=dp(100),
            disabled=True
        )
        self.listen_button.bind(
            on_release=self.start_listening
        )
        root.add_widget(self.listen_button)

        self.close_button = Button(
            text="STOP VOICE",
            size_hint_y=None,
            height=dp(55)
        )
        self.close_button.bind(
            on_release=self.stop_voice
        )
        root.add_widget(self.close_button)

        self.ai_setup_button = Button(
            text="AI SETTINGS",
            size_hint_y=None,
            height=dp(48)
        )
        self.ai_setup_button.bind(on_release=self.show_ai_setup)
        root.add_widget(self.ai_setup_button)

        self.voice = None

        try:
            from native_voice import NativeVoice
            self.voice = NativeVoice(
                self.on_voice_result,
                self.on_voice_error,
                self.on_voice_ready,
                self.on_speech_done
            )
        except Exception as exc:
            self.status.text = "Voice initialization: " + str(exc)

        return root

    def show_ai_setup(self, *args):
        content = BoxLayout(
            orientation="vertical",
            padding=dp(14),
            spacing=dp(10)
        )
        content.add_widget(Label(
            text="API keys are stored only in this app's private storage.",
            size_hint_y=None,
            height=dp(44)
        ))
        gemini_input = TextInput(
            hint_text="Gemini API key (optional)",
            password=True,
            multiline=False,
            size_hint_y=None,
            height=dp(48)
        )
        openrouter_input = TextInput(
            hint_text="OpenRouter API key (optional)",
            password=True,
            multiline=False,
            size_hint_y=None,
            height=dp(48)
        )
        content.add_widget(gemini_input)
        content.add_widget(openrouter_input)

        buttons = BoxLayout(
            size_hint_y=None,
            height=dp(48),
            spacing=dp(8)
        )
        popup = Popup(
            title="JARVIS AI SETUP",
            content=content,
            size_hint=(0.92, 0.55),
            auto_dismiss=False
        )

        def save_keys(*_):
            gemini_key = gemini_input.text.strip()
            openrouter_key = openrouter_input.text.strip()
            if not gemini_key and not openrouter_key:
                self.status.text = "API key உள்ளிடப்படவில்லை."
                return
            if gemini_key and len(gemini_key) < 20:
                self.status.text = "Gemini API key சரிபார்க்கவும்."
                return
            if openrouter_key and not openrouter_key.startswith("sk-or-"):
                self.status.text = "OpenRouter API key சரிபார்க்கவும்."
                return
            try:
                from jarvis import GEMINI_KEY, CONFIG, config, save
                if gemini_key:
                    GEMINI_KEY.parent.mkdir(parents=True, exist_ok=True)
                    GEMINI_KEY.write_text(gemini_key, encoding="utf-8")
                    os.chmod(GEMINI_KEY, 0o600)
                if openrouter_key:
                    config["api_key"] = openrouter_key
                    save(CONFIG, config)
                popup.dismiss()
                self.status.text = "JARVIS AI அமைப்பு சேமிக்கப்பட்டது."
                self.say("AI அமைப்பு சேமிக்கப்பட்டது சார்.")
            except Exception as exc:
                self.status.text = "AI setup error: " + str(exc)[:100]

        save_button = Button(text="SAVE")
        save_button.bind(on_release=save_keys)
        cancel_button = Button(text="CANCEL")
        cancel_button.bind(on_release=lambda *_: popup.dismiss())
        buttons.add_widget(save_button)
        buttons.add_widget(cancel_button)
        content.add_widget(buttons)
        popup.open()

    def on_voice_ready(self):
        def begin(dt):
            if self.power:
                self.listen_button.disabled = False
                self.status.text = "JARVIS ON - பேசுங்கள் சார்."
                self.say("வணக்கம் சார். JARVIS தயாராக உள்ளது. பேசுங்கள்.")
        Clock.schedule_once(begin, 0)

    def power_change(self, instance, value):
        self.power = bool(value)
        self.listen_button.disabled = not self.power

        if self.power:
            self.status.text = "JARVIS ON - Voice system தயாராகிறது..."
            if self.voice and self.voice.ready:
                self.say("JARVIS மீண்டும் இயக்கப்பட்டது. பேசுங்கள் சார்.")
        else:
            self.stop_voice()
            self.status.text = "JARVIS OFF"

    def say(self, message):
        if self.voice:
            self.voice.speak(message)

    def start_listening(self, *args):
        if not self.power or self.busy:
            return

        if not self.voice:
            self.status.text = "Native voice unavailable."
            return

        self.busy = True
        self.status.text = "கேட்கிறேன் சார்..."
        self.listen_button.disabled = True

        try:
            self.voice.listen()
        except Exception as exc:
            self.on_voice_error(str(exc))

    def on_voice_result(self, command):
        Clock.schedule_once(
            lambda dt: self.process_command(command), 0
        )

    def process_command(self, command):
        if not self.power:
            self.busy = False
            return

        command = str(command or "").strip()

        if not command:
            self.on_voice_error("கட்டளை கிடைக்கவில்லை.")
            return

        low = command.lower()

        if any(x in low for x in [
            "jarvis off", "ஜார்விஸ் ஆஃப்",
            "நிறுத்து", "மூடு"
        ]):
            self.say("JARVIS ஆஃப் செய்யப்படுகிறது.")
            self.power_switch.active = False
            return

        self.status.text = "Master Brain செயல்படுகிறது..."

        threading.Thread(
            target=self.run_master,
            args=(command,),
            daemon=True
        ).start()

    def run_master(self, command):
        try:
            from modules.master_brain import execute_voice_command
            result = execute_voice_command(command)

            answer = result.get(
                "answer",
                result.get("message", "பதில் கிடைக்கவில்லை.")
            )

            if result.get("status") == "EXECUTION_ERROR":
                answer = "செயல்படுத்த முடியவில்லை. " + str(
                    result.get("error", "")
                )

        except Exception as exc:
            answer = (
                "Master Brain Error: "
                + type(exc).__name__
                + ": "
                + str(exc)[:200]
            )

        Clock.schedule_once(
            lambda dt: self.show_response(answer), 0
        )

    def show_response(self, answer):
        self.busy = False
        self.status.text = "JARVIS ON - அடுத்த கட்டளைக்குத் தயார்."
        self.listen_button.disabled = not self.power
        self.say(answer)

    def on_speech_done(self):
        def resume(dt):
            if self.power and not self.busy:
                self.start_listening()
        Clock.schedule_once(resume, 0.7)

    def on_voice_error(self, message):
        Clock.schedule_once(
            lambda dt: self.show_error(message), 0
        )

    def show_error(self, message):
        self.busy = False
        self.listen_button.disabled = not self.power
        self.status.text = "Voice: " + str(message)[:120]
        if self.power and "Speech recognition error" in str(message):
            Clock.schedule_once(lambda dt: self.start_listening(), 2)

    def stop_voice(self, *args):
        self.busy = False
        if self.voice:
            self.voice.stop()

        if hasattr(self, "listen_button"):
            self.listen_button.disabled = not self.power

    def on_stop(self):
        if self.voice:
            self.voice.close()


if __name__ == "__main__":
    JARVIS().run()

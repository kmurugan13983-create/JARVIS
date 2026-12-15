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
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.spinner import Spinner


APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))


class JARVIS(App):

    def build(self):
        self.title = "JARVIS PRO ULTRA"
        self.power = False
        self.busy = False
        self.voice = None

        os.environ.setdefault(
            "JARVIS_DATA_DIR",
            str(Path(self.user_data_dir) / "jarvis_data")
        )

        root = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(8)
        )

        # Header
        header = BoxLayout(
            size_hint_y=None,
            height=dp(58),
            spacing=dp(8)
        )

        header.add_widget(Label(
            text="[b]JARVIS[/b]",
            markup=True,
            font_size="25sp",
            halign="left"
        ))

        settings_button = Button(
            text="SETTINGS",
            size_hint_x=None,
            width=dp(95)
        )
        settings_button.bind(on_release=self.open_settings)
        header.add_widget(settings_button)

        header.add_widget(Label(
            text="POWER",
            size_hint_x=None,
            width=dp(65)
        ))

        self.power_switch = Switch(active=False)
        self.power_switch.bind(active=self.power_change)
        header.add_widget(self.power_switch)
        root.add_widget(header)

        self.status = Label(
            text="வணக்கம்! JARVIS தயாராக உள்ளது.",
            size_hint_y=None,
            height=dp(35),
            font_size="14sp"
        )
        root.add_widget(self.status)

        # Chat history
        self.scroll = ScrollView(
            do_scroll_x=False,
            bar_width=dp(4)
        )

        self.messages = GridLayout(
            cols=1,
            spacing=dp(10),
            padding=dp(8),
            size_hint_y=None
        )
        self.messages.bind(
            minimum_height=self.messages.setter("height")
        )

        self.scroll.add_widget(self.messages)
        root.add_widget(self.scroll)

        self.add_message(
            "JARVIS",
            "வணக்கம் சார்! என்னிடம் எதையும் கேளுங்கள்."
        )

        # Message input
        composer = BoxLayout(
            size_hint_y=None,
            height=dp(55),
            spacing=dp(6)
        )

        self.chat_input = TextInput(
            hint_text="உங்கள் செய்தியை எழுதுங்கள்...",
            multiline=False,
            size_hint_x=1,
            font_size="16sp",
            disabled=True
        )
        self.chat_input.bind(on_text_validate=self.send_text)
        composer.add_widget(self.chat_input)

        self.send_button = Button(
            text="SEND",
            size_hint_x=None,
            width=dp(75),
            disabled=True
        )
        self.send_button.bind(on_release=self.send_text)
        composer.add_widget(self.send_button)

        root.add_widget(composer)

        # Voice control
        self.listen_button = Button(
            text="🎤  TAP TO SPEAK",
            size_hint_y=None,
            height=dp(55),
            disabled=True
        )
        self.listen_button.bind(on_release=self.start_listening)
        root.add_widget(self.listen_button)

        self.close_button = Button(
            text="STOP VOICE",
            size_hint_y=None,
            height=dp(42)
        )
        self.close_button.bind(on_release=self.stop_voice)
        root.add_widget(self.close_button)

        try:
            from native_voice import NativeVoice
            self.voice = NativeVoice(
                self.on_voice_result,
                self.on_voice_error
            )
        except Exception as exc:
            self.status.text = "Voice initialization: " + str(exc)

        return root

    def open_settings(self, *args):
        from jarvis import get_provider_settings, save_provider_settings

        current = get_provider_settings()

        layout = BoxLayout(
            orientation="vertical",
            spacing=dp(10),
            padding=dp(12)
        )

        layout.add_widget(Label(
            text="AI PROVIDER",
            size_hint_y=None,
            height=dp(28)
        ))

        provider = Spinner(
            text=current["provider"],
            values=("auto", "gemini", "openrouter"),
            size_hint_y=None,
            height=dp(46)
        )
        layout.add_widget(provider)

        layout.add_widget(Label(
            text="Gemini API Key (blank = keep saved)",
            size_hint_y=None,
            height=dp(28)
        ))
        gemini_input = TextInput(
            hint_text="Enter Gemini API key",
            password=True,
            multiline=False,
            size_hint_y=None,
            height=dp(46)
        )
        layout.add_widget(gemini_input)

        layout.add_widget(Label(
            text="OpenRouter API Key (blank = keep saved)",
            size_hint_y=None,
            height=dp(28)
        ))
        openrouter_input = TextInput(
            hint_text="Enter OpenRouter API key",
            password=True,
            multiline=False,
            size_hint_y=None,
            height=dp(46)
        )
        layout.add_widget(openrouter_input)

        buttons = BoxLayout(
            size_hint_y=None,
            height=dp(48),
            spacing=dp(8)
        )

        popup = Popup(
            title="JARVIS SETTINGS",
            content=layout,
            size_hint=(0.94, 0.82),
            auto_dismiss=False
        )

        def save_settings(*_):
            try:
                save_provider_settings(
                    provider.text,
                    gemini_input.text,
                    openrouter_input.text
                )
                self.status.text = "AI settings saved successfully."
                popup.dismiss()
            except Exception as exc:
                self.status.text = "Settings error: " + str(exc)[:180]

        save_button = Button(text="SAVE")
        save_button.bind(on_release=save_settings)

        cancel_button = Button(text="CANCEL")
        cancel_button.bind(on_release=lambda *_: popup.dismiss())

        buttons.add_widget(save_button)
        buttons.add_widget(cancel_button)
        layout.add_widget(buttons)

        popup.open()

    def add_message(self, sender, message):
        text = str(message)

        bubble = Label(
            text=sender + ":\n" + text,
            size_hint_y=None,
            height=dp(60),
            halign="left",
            valign="middle",
            font_size="15sp",
            padding=(dp(12), dp(8))
        )

        bubble.text_size = (self.scroll.width - dp(35), None)

        def update_size(instance, size):
            instance.height = max(
                dp(55),
                size[1] + dp(22)
            )

        bubble.bind(texture_size=update_size)
        self.scroll.bind(
            width=lambda instance, width:
                setattr(
                    bubble,
                    "text_size",
                    (max(dp(100), width - dp(35)), None)
                )
        )

        self.messages.add_widget(bubble)

        Clock.schedule_once(
            lambda dt: setattr(self.scroll, "scroll_y", 0),
            0.1
        )

    def power_change(self, instance, value):
        self.power = bool(value)

        self.chat_input.disabled = not self.power
        self.send_button.disabled = not self.power
        self.listen_button.disabled = (
            not self.power or self.busy
        )

        if self.power:
            self.status.text = "JARVIS ON - தயாராக உள்ளது."
            self.say("வணக்கம் சார். JARVIS தயாராக உள்ளது.")
        else:
            self.stop_voice()
            self.status.text = "JARVIS OFF"

    def say(self, message):
        if self.voice:
            try:
                self.voice.speak(str(message))
            except Exception:
                pass

    def send_text(self, *args):
        if not self.power or self.busy:
            return

        question = self.chat_input.text.strip()
        if not question:
            return

        self.chat_input.text = ""
        self.add_message("நீங்கள்", question)
        self.start_chat(question)

    def start_chat(self, question):
        self.busy = True
        self.status.text = "JARVIS யோசிக்கிறது..."

        self.send_button.disabled = True
        self.listen_button.disabled = True

        threading.Thread(
            target=self.run_chat,
            args=(question,),
            daemon=True
        ).start()

    def run_chat(self, question):
        try:
            from jarvis import chat
            answer = chat(question)
        except Exception as exc:
            answer = (
                "JARVIS Error: "
                + type(exc).__name__
                + ": "
                + str(exc)[:200]
            )

        Clock.schedule_once(
            lambda dt: self.show_response(answer),
            0
        )

    def on_voice_result(self, command):
        Clock.schedule_once(
            lambda dt: self.process_command(command),
            0
        )

    def process_command(self, command):
        if not self.power:
            self.busy = False
            return

        command = str(command or "").strip()

        if not command:
            self.show_error("கட்டளை கிடைக்கவில்லை.")
            return

        low = command.lower()

        if any(x in low for x in [
            "jarvis off",
            "ஜார்விஸ் ஆஃப்",
            "நிறுத்து",
            "மூடு"
        ]):
            self.say("JARVIS ஆஃப் செய்யப்படுகிறது.")
            self.power_switch.active = False
            return

        self.add_message("நீங்கள்", command)
        self.busy = False
        self.start_voice_command(command)

    def start_voice_command(self, command):
        self.busy = True
        self.status.text = "Master Brain செயல்படுகிறது..."
        self.listen_button.disabled = True
        self.send_button.disabled = True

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
            lambda dt: self.show_response(answer),
            0
        )

    def show_response(self, answer):
        self.busy = False
        self.add_message("JARVIS", answer)
        self.status.text = "JARVIS ON - அடுத்த கேள்விக்குத் தயார்."

        self.send_button.disabled = not self.power
        self.listen_button.disabled = not self.power

        self.say(answer)

    def start_listening(self, *args):
        if not self.power or self.busy:
            return

        if not self.voice:
            self.status.text = "Native voice unavailable."
            return

        self.busy = True
        self.status.text = "கேட்கிறேன் சார்..."
        self.listen_button.disabled = True
        self.send_button.disabled = True

        try:
            self.voice.listen()
        except Exception as exc:
            self.show_error(str(exc))

    def on_voice_error(self, message):
        Clock.schedule_once(
            lambda dt: self.show_error(message),
            0
        )

    def show_error(self, message):
        self.busy = False
        self.status.text = "Voice: " + str(message)[:120]
        self.listen_button.disabled = not self.power
        self.send_button.disabled = not self.power

    def stop_voice(self, *args):
        if self.voice:
            try:
                self.voice.stop()
            except Exception:
                pass

        self.busy = False

        if hasattr(self, "listen_button"):
            self.listen_button.disabled = not self.power

        if hasattr(self, "send_button"):
            self.send_button.disabled = not self.power

    def on_stop(self):
        if self.voice:
            self.voice.close()


if __name__ == "__main__":
    JARVIS().run()

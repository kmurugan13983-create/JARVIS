import os
import sys
import threading
from pathlib import Path

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.core.text import LabelBase
from kivy.graphics import Color, RoundedRectangle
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
FONT_FILE = APP_DIR / "assets" / "fonts" / "NotoSansTamil.ttf"
FONT_NAME = "Roboto"
if FONT_FILE.exists():
    try:
        LabelBase.register(name="JarvisTamil", fn_regular=str(FONT_FILE))
        FONT_NAME = "JarvisTamil"
    except Exception as exc:
        print("Tamil font registration failed:", exc)

if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

Window.clearcolor = (0.035, 0.055, 0.09, 1)


def card_background(widget, color):
    with widget.canvas.before:
        Color(*color)
        shape = RoundedRectangle(
            pos=widget.pos, size=widget.size, radius=[dp(14)]
        )
    widget.bind(
        pos=lambda instance, value: setattr(shape, "pos", value),
        size=lambda instance, value: setattr(shape, "size", value)
    )


class JARVIS(App):
    def build(self):
        self.title = "JARVIS"
        self.power = False
        self.busy = False
        self.voice = None
        os.environ.setdefault(
            "JARVIS_DATA_DIR",
            str(Path(self.user_data_dir) / "jarvis_data")
        )

        root = BoxLayout(
            orientation="vertical",
            padding=[dp(14), dp(12), dp(14), dp(12)],
            spacing=dp(10)
        )

        header = BoxLayout(
            size_hint_y=None, height=dp(58), spacing=dp(8)
        )
        brand = Label(
            text="[b]JARVIS[/b]\n[size=10sp]PERSONAL AI ASSISTANT[/size]",
            markup=True, font_name=FONT_NAME, font_size="23sp",
            color=(0.92, 0.97, 1, 1), halign="left"
        )
        header.add_widget(brand)

        self.settings_button = Button(
            text="⚙ SETTINGS", size_hint_x=None, width=dp(112),
            font_name=FONT_NAME, background_normal="",
            background_color=(0.10, 0.22, 0.34, 1)
        )
        self.settings_button.bind(on_release=self.open_settings)
        header.add_widget(self.settings_button)

        self.power_button = Button(
            text="OFF", size_hint_x=None, width=dp(74),
            font_name=FONT_NAME, background_normal="",
            background_color=(0.35, 0.15, 0.18, 1)
        )
        self.power_button.bind(on_release=self.toggle_power)
        header.add_widget(self.power_button)
        root.add_widget(header)

        status_card = BoxLayout(
            size_hint_y=None, height=dp(48), padding=[dp(12), 0]
        )
        card_background(status_card, (0.07, 0.13, 0.20, 1))
        self.status = Label(
            text="JARVIS தயாராக உள்ளது. POWER-ஐ ON செய்யுங்கள்.",
            font_name=FONT_NAME, font_size="13sp",
            color=(0.35, 0.85, 0.95, 1), halign="left"
        )
        status_card.add_widget(self.status)
        root.add_widget(status_card)

        self.scroll = ScrollView(
            do_scroll_x=False, bar_width=dp(3), scroll_type=["bars", "content"]
        )
        self.messages = GridLayout(
            cols=1, spacing=dp(10), padding=[dp(2), dp(8)],
            size_hint_y=None
        )
        self.messages.bind(minimum_height=self.messages.setter("height"))
        self.scroll.add_widget(self.messages)
        root.add_widget(self.scroll)

        self.add_message(
            "JARVIS",
            "வணக்கம்! நான் தயாராக இருக்கிறேன். உங்கள் கேள்வியை எழுதலாம் அல்லது குரலில் கேட்கலாம்.",
            "assistant"
        )

        composer = BoxLayout(
            size_hint_y=None, height=dp(58), spacing=dp(8)
        )
        self.chat_input = TextInput(
            hint_text="இங்கே கேள்வியை எழுதுங்கள்...",
            multiline=False, font_name=FONT_NAME, font_size="16sp",
            padding=[dp(12), dp(14)], disabled=True,
            background_normal="", background_active="",
            background_color=(0.10, 0.15, 0.22, 1),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.58, 0.66, 0.75, 1), cursor_color=(0.3, 0.85, 1, 1)
        )
        self.chat_input.bind(on_text_validate=self.send_text)
        composer.add_widget(self.chat_input)

        self.send_button = Button(
            text="SEND", size_hint_x=None, width=dp(76),
            font_name=FONT_NAME, disabled=True, background_normal="",
            background_color=(0.05, 0.55, 0.72, 1)
        )
        self.send_button.bind(on_release=self.send_text)
        composer.add_widget(self.send_button)
        root.add_widget(composer)

        self.listen_button = Button(
            text="🎙  பேச தொடங்கு", size_hint_y=None, height=dp(54),
            font_name=FONT_NAME, disabled=True, background_normal="",
            background_color=(0.05, 0.43, 0.55, 1)
        )
        self.listen_button.bind(on_release=self.start_listening)
        root.add_widget(self.listen_button)

        self.stop_button = Button(
            text="குரலை நிறுத்து", size_hint_y=None, height=dp(42),
            font_name=FONT_NAME, background_normal="",
            background_color=(0.16, 0.20, 0.27, 1)
        )
        self.stop_button.bind(on_release=self.stop_voice)
        root.add_widget(self.stop_button)

        try:
            from native_voice import NativeVoice
            self.voice = NativeVoice(self.on_voice_result, self.on_voice_error)
        except Exception as exc:
            self.status.text = "Voice அமைப்பு: " + str(exc)[:100]

        return root

    def toggle_power(self, *_):
        self.power_switch_value(not self.power)

    def power_switch_value(self, value):
        self.power = bool(value)
        self.chat_input.disabled = not self.power
        self.send_button.disabled = not self.power or self.busy
        self.listen_button.disabled = not self.power or self.busy
        self.power_button.text = "ON" if self.power else "OFF"
        self.power_button.background_color = (
            (0.02, 0.48, 0.34, 1) if self.power else (0.35, 0.15, 0.18, 1)
        )
        if self.power:
            self.status.text = "JARVIS ON • கேட்கவும் பதிலளிக்கவும் தயார்"
            self.say("வணக்கம். JARVIS தயாராக உள்ளது.")
        else:
            self.stop_voice()
            self.status.text = "JARVIS OFF"

    def add_message(self, sender, message, kind="assistant"):
        panel = BoxLayout(
            orientation="vertical", size_hint_y=None,
            padding=[dp(13), dp(10)], spacing=dp(4)
        )
        panel.bind(
            minimum_height=lambda instance, value: setattr(instance, "height", value)
        )
        shade = (
            (0.08, 0.19, 0.27, 1) if kind == "assistant"
            else (0.12, 0.17, 0.25, 1)
        )
        card_background(panel, shade)
        heading = Label(
            text=sender, size_hint_y=None, height=dp(22),
            font_name=FONT_NAME, font_size="12sp",
            color=(0.30, 0.83, 0.94, 1), halign="left"
        )
        panel.add_widget(heading)
        body = Label(
            text=str(message), size_hint_y=None,
            font_name=FONT_NAME, font_size="15sp",
            color=(0.94, 0.96, 0.99, 1),
            halign="left", valign="top"
        )
        body.bind(
            width=lambda instance, value: setattr(instance, "text_size", (value, None)),
            texture_size=lambda instance, value: setattr(
                instance, "height", max(dp(24), value[1])
            )
        )
        body.text_size = (Window.width - dp(70), None)
        panel.add_widget(body)
        self.messages.add_widget(panel)
        Clock.schedule_once(lambda dt: setattr(self.scroll, "scroll_y", 0), 0.12)

    def open_settings(self, *_):
        from jarvis import get_provider_settings, save_provider_settings, set_offline_mode
        current = get_provider_settings()

        content = BoxLayout(
            orientation="vertical", padding=dp(16), spacing=dp(12)
        )
        card_background(content, (0.055, 0.09, 0.14, 1))
        title = Label(
            text="JARVIS அமைப்புகள்",
            size_hint_y=None, height=dp(38), font_name=FONT_NAME,
            font_size="20sp", color=(0.35, 0.85, 0.95, 1)
        )
        content.add_widget(title)
        content.add_widget(Label(
            text="AI சேவை தேர்வு", size_hint_y=None, height=dp(26),
            font_name=FONT_NAME, color=(0.9, 0.94, 1, 1)
        ))
        provider = Spinner(
            text=current.get("provider", "auto"),
            values=("auto", "gemini", "openrouter"),
            size_hint_y=None, height=dp(48), font_name=FONT_NAME
        )
        content.add_widget(provider)

        offline_row = BoxLayout(
            size_hint_y=None, height=dp(48), spacing=dp(8)
        )
        offline_row.add_widget(Label(
            text="Offline Mode", font_name=FONT_NAME,
            color=(0.9, 0.94, 1, 1), halign="left"
        ))
        offline_switch = Switch(active=bool(__import__("jarvis").config.get("offline", False)))
        offline_row.add_widget(offline_switch)
        content.add_widget(offline_row)

        gemini_state = "இணைக்கப்பட்டுள்ளது" if current.get("gemini_configured") else "இன்னும் அமைக்கப்படவில்லை"
        router_state = "இணைக்கப்பட்டுள்ளது" if current.get("openrouter_configured") else "இன்னும் அமைக்கப்படவில்லை"
        content.add_widget(Label(
            text="Gemini: " + gemini_state + "\nOpenRouter: " + router_state
                 + "\nAPI ரகசியங்கள் இந்தத் திரையில் காட்டப்படாது.",
            font_name=FONT_NAME, font_size="13sp",
            color=(0.68, 0.77, 0.87, 1), halign="left"
        ))

        buttons = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        popup = Popup(
            title="JARVIS SETTINGS", title_font=FONT_NAME,
            content=content, size_hint=(0.92, 0.70),
            separator_color=(0.1, 0.65, 0.8, 1)
        )

        def save_settings(*_):
            try:
                save_provider_settings(provider.text)
                set_offline_mode(offline_switch.active)
                self.status.text = "அமைப்புகள் சேமிக்கப்பட்டன."
                popup.dismiss()
            except Exception as exc:
                self.status.text = "Settings பிழை: " + str(exc)[:120]

        save_button = Button(
            text="சேமி", font_name=FONT_NAME, background_normal="",
            background_color=(0.02, 0.48, 0.60, 1)
        )
        save_button.bind(on_release=save_settings)
        cancel_button = Button(
            text="மூடு", font_name=FONT_NAME, background_normal="",
            background_color=(0.20, 0.25, 0.32, 1)
        )
        cancel_button.bind(on_release=lambda *_: popup.dismiss())
        buttons.add_widget(save_button)
        buttons.add_widget(cancel_button)
        content.add_widget(buttons)
        popup.open()

    def say(self, message):
        if self.voice:
            try:
                self.voice.speak(str(message))
            except Exception as exc:
                print("Native TTS:", exc)

    def send_text(self, *_):
        if not self.power or self.busy:
            return
        question = self.chat_input.text.strip()
        if not question:
            return
        self.chat_input.text = ""
        self.add_message("நீங்கள்", question, "user")
        self.start_chat(question)

    def start_chat(self, question):
        self.busy = True
        self.status.text = "JARVIS பதிலைத் தேடுகிறது..."
        self.send_button.disabled = True
        self.listen_button.disabled = True
        threading.Thread(target=self.run_chat, args=(question,), daemon=True).start()

    def run_chat(self, question):
        try:
            from jarvis import chat
            answer = chat(question)
        except Exception as exc:
            answer = "JARVIS பிழை: " + type(exc).__name__ + ": " + str(exc)[:220]
        Clock.schedule_once(lambda dt: self.show_response(answer), 0)

    def on_voice_result(self, command):
        Clock.schedule_once(lambda dt: self.process_command(command), 0)

    def process_command(self, command):
        if not self.power:
            self.busy = False
            return
        command = str(command or "").strip()
        if not command:
            self.show_error("குரல் தெளிவாக கிடைக்கவில்லை.")
            return
        self.add_message("நீங்கள்", command, "user")
        self.start_voice_command(command)

    def start_voice_command(self, command):
        self.busy = True
        self.status.text = "JARVIS கட்டளையைப் புரிந்துகொள்கிறது..."
        self.listen_button.disabled = True
        self.send_button.disabled = True
        threading.Thread(
            target=self.run_master, args=(command,), daemon=True
        ).start()

    def run_master(self, command):
        try:
            from modules.master_brain import execute_voice_command
            result = execute_voice_command(command)
            answer = result.get(
                "answer", result.get("message", "பதில் கிடைக்கவில்லை.")
            )
            if result.get("status") == "EXECUTION_ERROR":
                answer = "செயல்படுத்த முடியவில்லை. " + str(
                    result.get("error", "")
                )
        except Exception as exc:
            answer = (
                "Master Brain பிழை: " + type(exc).__name__ + ": "
                + str(exc)[:200]
            )
        Clock.schedule_once(lambda dt: self.show_response(answer), 0)

    def show_response(self, answer):
        self.busy = False
        self.add_message("JARVIS", answer, "assistant")
        self.status.text = "JARVIS ON • அடுத்த கேள்விக்குத் தயார்"
        self.send_button.disabled = not self.power
        self.listen_button.disabled = not self.power
        self.say(answer)

    def start_listening(self, *_):
        if not self.power or self.busy:
            return
        if not self.voice:
            self.show_error("Android குரல் வசதி கிடைக்கவில்லை.")
            return
        self.busy = True
        self.status.text = "கேட்கிறேன்... தமிழில் பேசுங்கள்"
        self.listen_button.disabled = True
        self.send_button.disabled = True
        try:
            self.voice.listen()
        except Exception as exc:
            self.show_error(str(exc))

    def on_voice_error(self, message):
        Clock.schedule_once(lambda dt: self.show_error(message), 0)

    def show_error(self, message):
        self.busy = False
        self.status.text = "குரல்: " + str(message)[:120]
        self.listen_button.disabled = not self.power
        self.send_button.disabled = not self.power

    def stop_voice(self, *_):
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

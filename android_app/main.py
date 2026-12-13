import os
import sys
import threading
from pathlib import Path

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.switch import Switch
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.core.text import LabelBase

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

FONT_NAME = "Roboto"
TAMIL_FONT = APP_DIR / "assets" / "NotoSansTamil-Regular.ttf"
if TAMIL_FONT.is_file():
    try:
        LabelBase.register(name="JARVISTamil", fn_regular=str(TAMIL_FONT))
        FONT_NAME = "JARVISTamil"
    except Exception:
        pass

BG = (0.035, 0.047, 0.078, 1)
PANEL = (0.075, 0.094, 0.145, 1)
USER_BUBBLE = (0.10, 0.25, 0.43, 1)
BOT_BUBBLE = (0.09, 0.12, 0.18, 1)
ACCENT = (0.20, 0.72, 0.95, 1)
TEXT = (0.92, 0.95, 1, 1)
MUTED = (0.58, 0.66, 0.77, 1)


class JARVIS(App):
    def build(self):
        self.title = "JARVIS AI"
        os.environ["JARVIS_DATA_DIR"] = str(Path(self.user_data_dir) / "jarvis")
        Window.clearcolor = BG
        self.power = False
        self.busy = False
        self.engine = None
        self.voice = None

        root = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(8))

        header = BoxLayout(size_hint_y=None, height=dp(58), spacing=dp(8))
        brand = BoxLayout(orientation="vertical", spacing=0)
        brand.add_widget(Label(
            text="[b]J.A.R.V.I.S[/b]", markup=True, color=ACCENT,
            font_name=FONT_NAME, font_size="22sp", halign="left",
            valign="bottom"
        ))
        brand.add_widget(Label(
            text="PERSONAL AI ASSISTANT", color=MUTED,
            font_name=FONT_NAME, font_size="9sp", halign="left",
            valign="top"
        ))
        header.add_widget(brand)
        header.add_widget(Widget())
        self.power_label = Label(text="OFF", color=MUTED, font_name=FONT_NAME,
                                 font_size="12sp", size_hint_x=None, width=dp(34))
        header.add_widget(self.power_label)
        self.power_switch = Switch(active=False, size_hint_x=None, width=dp(52))
        self.power_switch.bind(active=self.power_change)
        header.add_widget(self.power_switch)
        root.add_widget(header)

        toolbar = BoxLayout(size_hint_y=None, height=dp(38), spacing=dp(8))
        self.status = Label(text="தொடங்குகிறது...", color=MUTED,
                            font_name=FONT_NAME, font_size="12sp",
                            halign="left")
        toolbar.add_widget(self.status)
        settings_btn = self._button("⚙", PANEL, dp(42))
        settings_btn.bind(on_release=self.open_settings)
        toolbar.add_widget(settings_btn)
        features_btn = self._button("BRAIN", PANEL, dp(68))
        features_btn.bind(on_release=self.open_features)
        toolbar.add_widget(features_btn)
        root.add_widget(toolbar)

        self.chat_scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        self.chat_list = GridLayout(cols=1, spacing=dp(10), padding=(dp(2), dp(8)),
                                    size_hint_y=None)
        self.chat_list.bind(minimum_height=self.chat_list.setter("height"))
        self.chat_scroll.add_widget(self.chat_list)
        root.add_widget(self.chat_scroll)

        composer = BoxLayout(size_hint_y=None, height=dp(58), spacing=dp(7))
        self.message_input = TextInput(
            hint_text="JARVIS-ிடம் கேளுங்கள்...",
            multiline=False, font_name=FONT_NAME, font_size="15sp",
            foreground_color=TEXT, hint_text_color=MUTED,
            background_normal="", background_active="",
            background_color=PANEL, cursor_color=ACCENT,
            padding=(dp(13), dp(15)), disabled=True
        )
        self.message_input.bind(on_text_validate=self.send_text)
        composer.add_widget(self.message_input)
        self.mic_button = self._button("🎙", USER_BUBBLE, dp(48))
        self.mic_button.disabled = True
        self.mic_button.bind(on_release=self.start_listening)
        composer.add_widget(self.mic_button)
        self.send_button = self._button("➤", ACCENT, dp(48))
        self.send_button.disabled = True
        self.send_button.bind(on_release=self.send_text)
        composer.add_widget(self.send_button)
        root.add_widget(composer)

        self._add_message("assistant",
            "வணக்கம்! நான் JARVIS. உரையாடவும் அல்லது மைக் பொத்தானை அழுத்திப் பேசவும். "
            "Power ON நிலையில் AI இயங்கும்.")
        try:
            from native_voice import NativeVoice
            self.voice = NativeVoice(self.on_voice_result, self.on_voice_error)
        except Exception as exc:
            self.status.text = "Voice: " + str(exc)[:80]

        # The assistant starts ON after installation; Android asks for microphone
        # permission through NativeVoice and the user can still deny it.
        Clock.schedule_once(lambda _dt: setattr(self.power_switch, "active", True), 0.4)
        Clock.schedule_once(self.restore_history, 0.8)
        return root

    def _button(self, text, color, width):
        button = Button(text=text, size_hint_x=None, width=width,
                        background_normal="", background_down="",
                        background_color=color, color=TEXT,
                        font_name=FONT_NAME, font_size="14sp")
        return button

    def _get_engine(self):
        if self.engine is None:
            os.environ["JARVIS_DATA_DIR"] = str(Path(self.user_data_dir) / "jarvis")
            self.engine = __import__("jarvis")
        return self.engine

    def restore_history(self, *_args):
        try:
            engine = self._get_engine()
            for item in engine.memory[-16:]:
                role = item.get("role", "assistant")
                content = item.get("content", "")
                if content:
                    self._add_message(role, str(content), scroll=False)
            if not engine.config.get("gemini_api_key") and not engine.config.get("api_key"):
                self._add_message(
                    "assistant",
                    "AI சேவையை இணைக்க ⚙ Settings-ல் Gemini அல்லது OpenRouter API key அமைக்கவும்.",
                    scroll=False
                )
            self._scroll_bottom()
        except Exception as exc:
            self.status.text = "Memory: " + str(exc)[:70]

    def _add_message(self, role, message, scroll=True):
        is_user = role == "user"
        row = BoxLayout(orientation="horizontal", size_hint_y=None,
                        padding=(dp(2), 0))
        bubble = BoxLayout(orientation="vertical", padding=(dp(13), dp(10)),
                           size_hint=(0.88, None), pos_hint={"right": 1} if is_user else {"x": 0})
        with bubble.canvas.before:
            Color(*(USER_BUBBLE if is_user else BOT_BUBBLE))
            bubble.bg = RoundedRectangle(pos=bubble.pos, size=bubble.size,
                                         radius=[dp(15)])
        bubble.bind(pos=lambda obj, val: setattr(obj.bg, "pos", val),
                    size=lambda obj, val: setattr(obj.bg, "size", val))
        label = Label(text=str(message), color=TEXT, font_name=FONT_NAME,
                      font_size="14sp", halign="left", valign="middle",
                      size_hint_y=None)
        label.bind(width=lambda obj, width: setattr(obj, "text_size", (width, None)))
        label.bind(texture_size=lambda obj, size: setattr(obj, "height", size[1] + dp(3)))
        label.text_size = (Window.width * 0.72, None)
        bubble.add_widget(label)
        bubble.height = max(dp(48), label.height + dp(20))
        label.bind(height=lambda obj, value: setattr(bubble, "height", max(dp(48), value + dp(20))))
        if is_user:
            row.add_widget(Widget())
            row.add_widget(bubble)
        else:
            row.add_widget(bubble)
            row.add_widget(Widget())
        row.height = bubble.height
        bubble.bind(height=lambda _obj, value: setattr(row, "height", value))
        self.chat_list.add_widget(row)
        if scroll:
            self._scroll_bottom()

    def _scroll_bottom(self, *_args):
        Clock.schedule_once(lambda _dt: setattr(self.chat_scroll, "scroll_y", 0), 0.08)

    def power_change(self, _instance, value):
        self.power = bool(value)
        self.power_label.text = "ON" if self.power else "OFF"
        self.power_label.color = ACCENT if self.power else MUTED
        self.message_input.disabled = not self.power or self.busy
        self.send_button.disabled = not self.power or self.busy
        self.mic_button.disabled = not self.power or self.busy
        if self.power:
            self.status.text = "JARVIS இயங்குகிறது"
            if self.voice:
                self.voice.speak("வணக்கம். JARVIS தயாராக உள்ளது.")
        else:
            self.status.text = "JARVIS நிறுத்தப்பட்டுள்ளது"
            if self.voice:
                self.voice.stop()

    def send_text(self, *_args):
        message = self.message_input.text.strip()
        if not message or not self.power or self.busy:
            return
        self.message_input.text = ""
        self.process_message(message, source="text")

    def process_message(self, message, source="text"):
        if not self.power or self.busy:
            return
        message = str(message).strip()
        if not message:
            return
        self._add_message("user", message)
        self.busy = True
        self.status.text = "JARVIS யோசிக்கிறது..."
        self.message_input.disabled = True
        self.send_button.disabled = True
        self.mic_button.disabled = True
        threading.Thread(target=self._run_brain,
                         args=(message, source), daemon=True).start()

    def _run_brain(self, message, source):
        try:
            # Text and voice share the same JARVIS master-brain entry point.
            from modules.app_integration import execute
            result = execute(message)
            answer = result.get(
                "answer",
                result.get("message", "பதில் கிடைக்கவில்லை.")
            )
            answer = str(answer or "பதில் கிடைக்கவில்லை.")
        except Exception as exc:
            answer = "JARVIS பிழை: " + type(exc).__name__ + ": " + str(exc)[:240]
        Clock.schedule_once(lambda _dt: self._show_answer(answer, source), 0)

    def _show_answer(self, answer, source):
        self._add_message("assistant", answer)
        self.busy = False
        self.status.text = "JARVIS தயாராக உள்ளது"
        self.message_input.disabled = not self.power
        self.send_button.disabled = not self.power
        self.mic_button.disabled = not self.power
        if source == "voice" and self.voice:
            self.voice.speak(answer)

    def start_listening(self, *_args):
        if not self.power or self.busy:
            return
        if not self.voice:
            self.status.text = "Voice engine கிடைக்கவில்லை"
            return
        self.status.text = "கேட்கிறேன்... பேசுங்கள்"
        self.mic_button.disabled = True
        self.voice.listen()

    def on_voice_result(self, command):
        Clock.schedule_once(lambda _dt: self.process_message(command, "voice"), 0)

    def on_voice_error(self, message):
        Clock.schedule_once(lambda _dt: self._voice_error(message), 0)

    def _voice_error(self, message):
        self.status.text = "Voice: " + str(message)[:90]
        self.mic_button.disabled = not self.power or self.busy

    def open_settings(self, *_args):
        engine = self._get_engine()
        content = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(9))
        content.add_widget(Label(text="AI PROVIDER", color=TEXT, font_name=FONT_NAME,
                                 size_hint_y=None, height=dp(28)))
        provider = Spinner(text=engine.config.get("provider", "auto"),
                           values=("auto", "gemini", "openrouter"),
                           size_hint_y=None, height=dp(44))
        content.add_widget(provider)
        content.add_widget(Label(text="Gemini API key", color=MUTED,
                                 font_name=FONT_NAME, size_hint_y=None, height=dp(24)))
        gemini_key = TextInput(text=engine.config.get("gemini_api_key", ""),
                               password=True, multiline=False, font_name=FONT_NAME,
                               size_hint_y=None, height=dp(44))
        content.add_widget(gemini_key)
        content.add_widget(Label(text="OpenRouter API key", color=MUTED,
                                 font_name=FONT_NAME, size_hint_y=None, height=dp(24)))
        router_key = TextInput(text=engine.config.get("api_key", ""),
                               password=True, multiline=False, font_name=FONT_NAME,
                               size_hint_y=None, height=dp(44))
        content.add_widget(router_key)
        buttons = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        popup = Popup(title="JARVIS SETTINGS", content=content,
                      size_hint=(0.92, 0.72), separator_color=ACCENT)
        save_btn = self._button("SAVE", ACCENT, dp(100))
        cancel_btn = self._button("CANCEL", PANEL, dp(100))
        def save_settings(*_):
            engine.config["provider"] = provider.text
            engine.config["gemini_api_key"] = gemini_key.text.strip()
            engine.config["api_key"] = router_key.text.strip()
            engine.save(engine.CONFIG, engine.config)
            popup.dismiss()
            self.status.text = "AI அமைப்புகள் சேமிக்கப்பட்டன"
        save_btn.bind(on_release=save_settings)
        cancel_btn.bind(on_release=lambda *_: popup.dismiss())
        buttons.add_widget(Widget())
        buttons.add_widget(cancel_btn)
        buttons.add_widget(save_btn)
        content.add_widget(buttons)
        popup.open()

    def open_features(self, *_args):
        try:
            from modules.app_integration import feature_inventory, module_inventory
            features = feature_inventory()
            bundled_modules = module_inventory()
        except Exception:
            bundled_modules = []
            features = [{"number": i, "name": "JARVIS Module " + str(i),
                         "description": "Integrated module"} for i in range(1, 38)]
        listing = GridLayout(cols=1, spacing=dp(7), padding=dp(10),
                             size_hint_y=None)
        listing.bind(minimum_height=listing.setter("height"))
        listing.add_widget(Label(
            text="MASTER BRAIN CONNECTED  •  " + str(len(bundled_modules)) +
                 " MODULE SOURCES  •  " + str(len(features)) + " FEATURES",
            color=ACCENT, font_name=FONT_NAME, font_size="12sp",
            halign="left", valign="middle", size_hint_y=None, height=dp(44)
        ))
        for feature in features:
            listing.add_widget(Label(
                text=str(feature["number"]) + ". " + feature["name"] +
                     "\n" + feature.get("description", ""),
                color=TEXT, font_name=FONT_NAME, font_size="12sp",
                halign="left", valign="middle", size_hint_y=None, height=dp(58)
            ))
        scroll = ScrollView()
        scroll.add_widget(listing)
        Popup(title="JARVIS BRAIN • FEATURE REGISTRY",
              content=scroll, size_hint=(0.94, 0.82),
              separator_color=ACCENT).open()

    def on_stop(self):
        if self.voice:
            self.voice.close()


if __name__ == "__main__":
    JARVIS().run()

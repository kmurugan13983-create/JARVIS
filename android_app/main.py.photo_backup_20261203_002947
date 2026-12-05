import os
import sys
import threading

APP_DIR = os.path.dirname(os.path.abspath(__file__))
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button


class JarvisAndroidApp(App):
    def build(self):
        self.title = "JARVIS"
        root = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(8)
        )

        title = Label(
            text="[b]JARVIS PRO ULTRA[/b]",
            markup=True,
            font_size="24sp",
            size_hint_y=None,
            height=dp(52)
        )
        root.add_widget(title)

        self.status = Label(
            text="வணக்கம் சார். JARVIS தயாராக உள்ளது.",
            size_hint_y=None,
            height=dp(42)
        )
        root.add_widget(self.status)

        self.output = TextInput(
            text="JARVIS: வணக்கம் சார்! என்ன உதவி வேண்டும்?",
            readonly=True,
            multiline=True,
            font_size="16sp"
        )
        root.add_widget(self.output)

        bottom = BoxLayout(
            size_hint_y=None,
            height=dp(54),
            spacing=dp(6)
        )

        self.question = TextInput(
            hint_text="உங்கள் கேள்வியை எழுதுங்கள்...",
            multiline=False,
            font_size="16sp"
        )
        self.question.bind(on_text_validate=self.send_message)
        bottom.add_widget(self.question)

        self.send_button = Button(
            text="SEND",
            size_hint_x=None,
            width=dp(85)
        )
        self.send_button.bind(on_release=self.send_message)
        bottom.add_widget(self.send_button)

        root.add_widget(bottom)
        return root

    def send_message(self, *args):
        question = self.question.text.strip()
        if not question:
            return

        self.question.text = ""
        self.output.text += "\n\nYou: " + question
        self.status.text = "JARVIS பதில் தயாரிக்கிறது..."
        self.send_button.disabled = True

        threading.Thread(
            target=self.ask_jarvis,
            args=(question,),
            daemon=True
        ).start()

    def ask_jarvis(self, question):
        try:
            from jarvis import chat
            answer = str(chat(question))
        except Exception as exc:
            answer = (
                "JARVIS Error: "
                + type(exc).__name__
                + ": "
                + str(exc)[:500]
            )

        Clock.schedule_once(
            lambda dt: self.show_answer(answer),
            0
        )

    def show_answer(self, answer):
        self.output.text += "\n\nJARVIS: " + answer
        self.status.text = "JARVIS தயாராக உள்ளது."
        self.send_button.disabled = False


if __name__ == "__main__":
    JarvisAndroidApp().run()

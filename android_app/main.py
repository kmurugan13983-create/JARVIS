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
from kivy.uix.image import Image
from kivy.uix.screenmanager import ScreenManager, Screen


class JarvisAndroidApp(App):
    def build(self):
        self.title = "JARVIS PRO ULTRA"
        self.manager = ScreenManager()

        self.chat_screen = Screen(name="chat")
        self.photo_screen = Screen(name="photo")

        self.build_chat()
        self.build_photo()

        self.manager.add_widget(self.chat_screen)
        self.manager.add_widget(self.photo_screen)
        return self.manager

    def build_chat(self):
        root = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(8)
        )

        root.add_widget(Label(
            text="[b]JARVIS PRO ULTRA[/b]",
            markup=True,
            font_size="24sp",
            size_hint_y=None,
            height=dp(52)
        ))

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
        self.question.bind(
            on_text_validate=self.send_message
        )
        bottom.add_widget(self.question)

        self.send_button = Button(
            text="SEND",
            size_hint_x=None,
            width=dp(85)
        )
        self.send_button.bind(
            on_release=self.send_message
        )
        bottom.add_widget(self.send_button)
        root.add_widget(bottom)

        photo_button = Button(
            text="PHOTO GALLERY / CAMERA",
            size_hint_y=None,
            height=dp(52)
        )
        photo_button.bind(
            on_release=lambda *_: self.open_photo()
        )
        root.add_widget(photo_button)

        self.chat_screen.add_widget(root)

    def build_photo(self):
        root = BoxLayout(
            orientation="vertical",
            padding=dp(12),
            spacing=dp(10)
        )

        root.add_widget(Label(
            text="[b]JARVIS PHOTO SYSTEM[/b]",
            markup=True,
            font_size="22sp",
            size_hint_y=None,
            height=dp(55)
        ))

        self.photo_status = Label(
            text="படத்தைத் தேர்வு செய்யுங்கள்",
            size_hint_y=None,
            height=dp(45)
        )
        root.add_widget(self.photo_status)

        self.preview = Image(
            source="",
            allow_stretch=True,
            keep_ratio=True
        )
        root.add_widget(self.preview)

        gallery = Button(
            text="OPEN PHOTO GALLERY",
            size_hint_y=None,
            height=dp(55)
        )
        gallery.bind(on_release=self.open_gallery)
        root.add_widget(gallery)

        camera_button = Button(
            text="OPEN CAMERA",
            size_hint_y=None,
            height=dp(55)
        )
        camera_button.bind(on_release=self.open_camera)
        root.add_widget(camera_button)

        back = Button(
            text="BACK TO JARVIS CHAT",
            size_hint_y=None,
            height=dp(50)
        )
        back.bind(
            on_release=lambda *_: self.back_to_chat()
        )
        root.add_widget(back)

        self.photo_screen.add_widget(root)

    def open_photo(self):
        self.manager.current = "photo"

    def back_to_chat(self):
        self.manager.current = "chat"

    def show_photo(self, path):
        if not path or not os.path.isfile(path):
            self.photo_status.text = "படத்தைத் திறக்க முடியவில்லை"
            return

        try:
            self.preview.source = path
            self.preview.reload()
            self.photo_status.text = "PHOTO LOADED SUCCESS"
        except Exception as exc:
            self.photo_status.text = "Photo Error: " + str(exc)[:150]

    def open_gallery(self, *args):
        try:
            from plyer import filechooser
            filechooser.open_file(
                on_selection=self.gallery_selected,
                filters=["*.png", "*.jpg", "*.jpeg", "*.webp"]
            )
            self.photo_status.text = "Gallery திறக்கப்படுகிறது..."
        except Exception as exc:
            self.photo_status.text = "Gallery Error: " + str(exc)[:180]

    def gallery_selected(self, selection):
        if selection:
            Clock.schedule_once(
                lambda dt: self.show_photo(selection[0]), 0
            )

    def open_camera(self, *args):
        try:
            from plyer import camera
            path = os.path.join(
                self.user_data_dir, "jarvis_photo.jpg"
            )
            camera.take_picture(
                filename=path,
                on_complete=self.camera_complete
            )
            self.photo_status.text = "Camera திறக்கப்படுகிறது..."
        except Exception as exc:
            self.photo_status.text = "Camera Error: " + str(exc)[:180]

    def camera_complete(self, path):
        if path:
            Clock.schedule_once(
                lambda dt: self.show_photo(path), 0
            )
        else:
            Clock.schedule_once(
                lambda dt: setattr(
                    self.photo_status, "text",
                    "Camera படம் கிடைக்கவில்லை"
                ), 0
            )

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
            os.environ["JARVIS_DATA_DIR"] = self.user_data_dir
            os.makedirs(self.user_data_dir, exist_ok=True)
            from jarvis import chat
            answer = str(chat(question))
        except Exception as exc:
            answer = (
                "JARVIS Error: "
                + type(exc).__name__
                + ": " + str(exc)[:500]
            )

        Clock.schedule_once(
            lambda dt: self.show_answer(answer), 0
        )

    def show_answer(self, answer):
        self.output.text += "\n\nJARVIS: " + answer
        self.status.text = "JARVIS தயாராக உள்ளது."
        self.send_button.disabled = False


if __name__ == "__main__":
    JarvisAndroidApp().run()

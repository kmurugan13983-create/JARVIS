import os, sys, threading
from pathlib import Path
from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.switch import Switch
from kivy.uix.textinput import TextInput
from kivy.uix.image import Image

APP_DIR = Path(__file__).resolve().parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

class JARVIS(App):
    def build(self):
        self.title = "JARVIS PRO ULTRA"
        self.rootbox = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(10))
        self.rootbox.add_widget(Label(text="[b]JARVIS PRO ULTRA[/b]", markup=True, font_size="26sp", size_hint_y=None, height=dp(55)))
        self.status = Label(text="வணக்கம் சார். JARVIS தயாராக உள்ளது.", size_hint_y=None, height=dp(40))
        self.rootbox.add_widget(self.status)
        self.power = True
        self.text_on = False
        self.photo_on = False
        self.add_switch("JARVIS POWER", True, self.power_change)
        self.add_switch("TEXT", False, self.text_change)
        self.add_switch("PHOTO", False, self.photo_change)

        self.chat = BoxLayout(orientation="vertical", spacing=dp(6))
        self.output = TextInput(text="JARVIS: வணக்கம் சார்! என்ன உதவி வேண்டும்?", readonly=True, font_size="16sp")
        self.chat.add_widget(self.output)
        row = BoxLayout(size_hint_y=None, height=dp(50), spacing=dp(6))
        self.question = TextInput(hint_text="உங்கள் கேள்வியை எழுதுங்கள்", multiline=False)
        self.question.bind(on_text_validate=self.send)
        row.add_widget(self.question)
        send = Button(text="SEND", size_hint_x=None, width=dp(85))
        send.bind(on_release=self.send)
        row.add_widget(send)
        self.chat.add_widget(row)
        self.rootbox.add_widget(self.chat)

        self.photo = BoxLayout(orientation="vertical", spacing=dp(6))
        self.preview = Image()
        self.photo.add_widget(self.preview)
        gallery = Button(text="GALLERY", size_hint_y=None, height=dp(48))
        gallery.bind(on_release=self.gallery)
        camera = Button(text="CAMERA", size_hint_y=None, height=dp(48))
        camera.bind(on_release=self.camera)
        self.photo.add_widget(gallery)
        self.photo.add_widget(camera)
        self.rootbox.add_widget(self.photo)
        self.refresh()
        return self.rootbox

    def add_switch(self, title, value, callback):
        row = BoxLayout(size_hint_y=None, height=dp(48))
        row.add_widget(Label(text=title, font_size="18sp"))
        sw = Switch(active=value)
        sw.bind(active=lambda obj, val: callback(val))
        row.add_widget(sw)
        self.rootbox.add_widget(row)

    def power_change(self, val):
        self.power = val
        if not val:
            self.text_on = self.photo_on = False
        self.refresh()

    def text_change(self, val):
        self.text_on = val if self.power else False
        self.refresh()

    def photo_change(self, val):
        self.photo_on = val if self.power else False
        self.refresh()

    def refresh(self):
        for widget, visible in ((self.chat, self.power and self.text_on), (self.photo, self.power and self.photo_on)):
            widget.opacity = 1 if visible else 0
            widget.disabled = not visible
            widget.size_hint_y = 1 if visible else None
            widget.height = dp(300) if visible else 0
        self.status.text = "JARVIS ON" if self.power else "JARVIS OFF"

    def send(self, *args):
        q = self.question.text.strip()
        if not q or not (self.power and self.text_on):
            return
        self.question.text = ""
        self.output.text += "\n\nYou: " + q
        self.status.text = "JARVIS பதில் தயாரிக்கிறது..."
        threading.Thread(target=self.ask, args=(q,), daemon=True).start()

    def ask(self, q):
        try:
            os.environ["JARVIS_DATA_DIR"] = str(Path(self.user_data_dir) / "jarvis_data")
            Path(os.environ["JARVIS_DATA_DIR"]).mkdir(parents=True, exist_ok=True)
            from jarvis import chat
            answer = str(chat(q))
        except Exception as e:
            answer = "JARVIS Error: " + type(e).__name__ + ": " + str(e)[:300]
        Clock.schedule_once(lambda dt: self.show_answer(answer), 0)

    def show_answer(self, answer):
        self.output.text += "\n\nJARVIS: " + answer
        self.status.text = "JARVIS தயாராக உள்ளது."

    def gallery(self, *args):
        try:
            from plyer import filechooser
            filechooser.open_file(on_selection=self.gallery_selected, filters=["*.png", "*.jpg", "*.jpeg", "*.webp"])
            self.status.text = "Gallery திறக்கப்படுகிறது..."
        except Exception as e:
            self.status.text = "Gallery Error: " + str(e)[:120]

    def gallery_selected(self, selection):
        if selection:
            Clock.schedule_once(lambda dt: self.show_photo(selection[0]), 0)

    def camera(self, *args):
        try:
            from plyer import camera
            path = str(Path(self.user_data_dir) / "jarvis_camera.jpg")
            camera.take_picture(filename=path, on_complete=self.camera_done)
            self.status.text = "Camera திறக்கப்படுகிறது..."
        except Exception as e:
            self.status.text = "Camera Error: " + str(e)[:120]

    def camera_done(self, path):
        if path:
            Clock.schedule_once(lambda dt: self.show_photo(path), 0)

    def show_photo(self, path):
        if path and os.path.isfile(path):
            self.preview.source = path
            self.preview.reload()
            self.status.text = "PHOTO LOADED"
        else:
            self.status.text = "படத்தைத் திறக்க முடியவில்லை"

if __name__ == "__main__":
    JARVIS().run()

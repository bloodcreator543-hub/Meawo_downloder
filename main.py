
import os
import threading
import yt_dlp

from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.properties import StringProperty, BooleanProperty
from kivy.core.window import Window

Window.clearcolor = (0.05, 0.05, 0.10, 1)

KV = '''
BoxLayout:
    orientation: 'vertical'
    padding: 20
    spacing: 15

    Label:
        text: '[b]MEAWO WORLD[/b]'
        markup: True
        font_size: '30sp'
        color: 0.3, 0.8, 1, 1
        size_hint_y: 0.15

    Label:
        text: 'Video Downloader'
        font_size: '18sp'
        size_hint_y: 0.08

    TextInput:
        id: video_url
        hint_text: 'Paste YouTube / Instagram link'
        multiline: False
        size_hint_y: 0.12
        font_size: '16sp'
        padding: 15

    Button:
        text: 'DOWNLOAD'
        size_hint_y: 0.12
        background_normal: ''
        background_color: 0.1, 0.5, 0.9, 1
        on_release: app.start_download()

    Label:
        text: app.progress_text
        size_hint_y: 0.15
        font_size: '16sp'

    Label:
        text: app.status_text
        size_hint_y: 0.15
        font_size: '15sp'
        color: 0.3, 1, 0.5, 1

    Widget:

    Label:
        text: 'Made with Meawo World'
        size_hint_y: 0.08
        color: 0.6, 0.6, 0.6, 1
'''

class MeawoWorld(App):

    progress_text = StringProperty("Ready to download")
    status_text = StringProperty("Paste your video link")
    downloading = BooleanProperty(False)

    def build(self):
        self.title = "Meawo World"
        root = Builder.load_string(KV)

        Clock.schedule_once(self.welcome, 0.5)

        return root

    def welcome(self, dt):
        popup = Popup(
            title="MEAWO WORLD",
            content=Label(
                text="Welcome to Meawo World ❤️",
                font_size="20sp"
            ),
            size_hint=(0.85, 0.3)
        )
        popup.open()

    def start_download(self):

        if self.downloading:
            return

        url = self.root.ids.video_url.text.strip()

        if not url:
            self.status_text = "Please paste a video link!"
            return

        if not url.startswith(("https://", "http://")):
            self.status_text = "Invalid video link!"
            return

        self.downloading = True
        self.progress_text = "Starting download..."
        self.status_text = "Please wait..."

        thread = threading.Thread(
            target=self.download_video,
            args=(url,),
            daemon=True
        )
        thread.start()

    def download_video(self, url):

        folder = "/storage/emulated/0/Movies/Meawo World"

        try:
            os.makedirs(folder, exist_ok=True)

            def progress_hook(data):

                if data["status"] == "downloading":

                    percent = data.get("_percent_str", "Downloading")

                    Clock.schedule_once(
                        lambda dt: setattr(
                            self, "progress_text",
                            "Progress: " + percent
                        )
                    )

                elif data["status"] == "finished":

                    Clock.schedule_once(
                        lambda dt: setattr(
                            self, "progress_text",
                            "Processing video..."
                        )
                    )

            options = {
                "format": "best[ext=mp4]/best",
                "outtmpl": os.path.join(
                    folder, "%(title).100s.%(ext)s"
                ),
                "noplaylist": True,
                "progress_hooks": [progress_hook],
                "quiet": True,
                "no_warnings": True
            }

            with yt_dlp.YoutubeDL(options) as ydl:
                ydl.download([url])

            Clock.schedule_once(
                lambda dt: self.download_success()
            )

        except Exception as e:

            error = str(e)[:180]

            Clock.schedule_once(
                lambda dt: self.download_error(error)
            )

    def download_success(self):

        self.downloading = False
        self.progress_text = "100% Complete"

        self.status_text = "लाडले, Download हो गया ❤️"

        popup = Popup(
            title="Download Complete",
            content=Label(
                text="लाडले, Download हो गया ❤️\n\n"
                     "Video Movies/Meawo World में सेव है।",
                font_size="18sp"
            ),
            size_hint=(0.9, 0.35)
        )

        popup.open()

    def download_error(self, error):

        self.downloading = False
        self.progress_text = "Download Failed"
        self.status_text = "Error: " + error


if __name__ == "__main__":
    MeawoWorld().run()
  

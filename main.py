import io
import os
import shutil
import sys
import threading

# Android (Kivy) me stdout/stderr kabhi None ya galat hote hain.
# yt-dlp unme likhta hai, isliye safe streams laga rahe hain.
for _name in ("stdout", "stderr"):
    _stream = getattr(sys, _name, None)
    if _stream is None or not callable(getattr(_stream, "write", None)):
        setattr(sys, _name, io.StringIO())

import yt_dlp

from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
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
        text_size: self.width, None
        halign: 'center'

    Widget:

    Label:
        text: 'Made with Meawo World'
        size_hint_y: 0.08
        color: 0.6, 0.6, 0.6, 1
'''

MOVIES_DIR = "/storage/emulated/0/Movies/Meawo World"


class QuietLogger:
    """yt-dlp ko kisi stream me likhne se rokta hai."""

    def debug(self, msg):
        pass

    def info(self, msg):
        pass

    def warning(self, msg):
        pass

    def error(self, msg):
        pass


def scan_file(path):
    """Gallery ko nayi video dikhane ke liye."""
    try:
        from jnius import autoclass
        activity = autoclass("org.kivy.android.PythonActivity").mActivity
        scanner = autoclass("android.media.MediaScannerConnection")
        scanner.scanFile(activity, [path], None, None)
    except Exception:
        pass


class MeawoWorld(App):

    progress_text = StringProperty("Ready to download")
    status_text = StringProperty("Paste your video link")
    downloading = BooleanProperty(False)

    def build(self):
        self.title = "Meawo World"
        root = Builder.load_string(KV)
        Clock.schedule_once(self.ask_permissions, 0.2)
        Clock.schedule_once(self.welcome, 0.5)
        return root

    def ask_permissions(self, dt):
        try:
            from android.permissions import request_permissions
            request_permissions([
                "android.permission.WRITE_EXTERNAL_STORAGE",
                "android.permission.READ_EXTERNAL_STORAGE",
                "android.permission.READ_MEDIA_VIDEO",
            ])
        except Exception:
            pass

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

        work_dir = os.path.join(self.user_data_dir, "downloads")

        try:
            os.makedirs(work_dir, exist_ok=True)

            def progress_hook(data):
                if data.get("status") == "downloading":
                    total = (data.get("total_bytes")
                             or data.get("total_bytes_estimate"))
                    done = data.get("downloaded_bytes") or 0
                    if total:
                        text = "Progress: %d%%" % int(done * 100 / total)
                    else:
                        text = "Downloading..."
                    Clock.schedule_once(
                        lambda dt, t=text: setattr(self, "progress_text", t)
                    )
                elif data.get("status") == "finished":
                    Clock.schedule_once(
                        lambda dt: setattr(
                            self, "progress_text", "Processing video..."
                        )
                    )

            options = {
                "format": "best[ext=mp4]/best",
                "outtmpl": os.path.join(work_dir, "%(title).100s.%(ext)s"),
                "noplaylist": True,
                "progress_hooks": [progress_hook],
                "logger": QuietLogger(),
                "quiet": True,
                "no_warnings": True,
                "noprogress": True,
                "color": "never",
            }

            with yt_dlp.YoutubeDL(options) as ydl:
                info = ydl.extract_info(url, download=True)
                path = None
                downloads = info.get("requested_downloads")
                if downloads:
                    pat

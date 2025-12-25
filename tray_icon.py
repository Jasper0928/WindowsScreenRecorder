from pystray import Icon, Menu, MenuItem
from PIL import Image, ImageDraw
import threading
import time
from recorder import ScreenRecorder
import datetime

class RecorderTray:
    def __init__(self):
        self.recorder = ScreenRecorder()
        self.icon = None
        self.image_off = self.create_image("black")
        self.image_on = self.create_image("red")

    def create_image(self, color):
        width = 64
        height = 64
        image = Image.new('RGB', (width, height), color)
        dc = ImageDraw.Draw(image)
        dc.rectangle((16, 16, 48, 48), fill="white")
        return image

    def on_record(self, icon, item):
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"recording_{timestamp}.mp4"
        self.recorder.output_filename = filename
        self.recorder.start_recording()
        icon.icon = self.image_on
        icon.title = "Recording..."
        # Force update menu state if needed, but pystray handles toggle states well via callables

    def on_stop(self, icon, item):
        self.recorder.stop_recording()
        icon.icon = self.image_off
        icon.title = "Ready"

    def on_exit(self, icon, item):
        if self.recorder.is_recording:
            self.recorder.stop_recording()
        icon.stop()

    def on_help(self, icon, item):
        import os
        try:
            # Open README.md with the default system editor
            os.startfile("README.md")
        except Exception as e:
            print(f"Could not open README: {e}")

    def run(self):
        menu = Menu(
            MenuItem('Start Recording', self.on_record, enabled=lambda item: not self.recorder.is_recording),
            MenuItem('Stop Recording', self.on_stop, enabled=lambda item: self.recorder.is_recording),
            MenuItem('Help / FAQ', self.on_help),
            MenuItem('Exit', self.on_exit)
        )

        self.icon = Icon("ScreenRecorder", self.image_off, "Screen Recorder Ready", menu)
        self.icon.run()

if __name__ == "__main__":
    app = RecorderTray()
    app.run()

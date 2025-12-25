import subprocess
import time
import os
import threading
import shutil

class ScreenRecorder:
    def __init__(self, output_filename="output.mp4"):
        self.output_filename = output_filename
        self.process = None
        self.is_recording = False
        self._check_ffmpeg()
        self.stderr_thread = None

    def _check_ffmpeg(self):
        if not shutil.which("ffmpeg"):
            raise FileNotFoundError("FFmpeg executable not found in PATH.")

    def _drain_stderr(self):
        if not self.process or not self.process.stderr:
            return
        try:
            with open("ffmpeg_log.txt", "w", encoding="utf-8") as f:
                for line in iter(self.process.stderr.readline, b''):
                    decoded_line = line.decode('utf-8', errors='ignore')
                    f.write(decoded_line)
                    f.flush()
        except Exception:
            pass

    def start_recording(self):
        if self.is_recording:
            return

        # Using DShow virtual devices for robust sync and capture
        # Adding 'volume=10dB' filter to boost audio as requested
        cmd = [
            "ffmpeg",
            "-y",
            "-f", "dshow",
            "-i", "video=screen-capture-recorder:audio=virtual-audio-capturer",
            
            "-c:v", "libx264",
            "-preset", "ultrafast",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            
            "-af", "volume=10dB", # Boost volume by 10 decibels (~3x)
            "-c:a", "aac",
            "-b:a", "192k",
            self.output_filename
        ]

        startupinfo = None
        creationflags = 0
        if os.name == 'nt':
            startupinfo = subprocess.STARTUPINFO()
            startupinfo.dwFlags |= subprocess.STARTF_USESHOWWINDOW
            # New process group for graceful 'q' command handling on Windows
            creationflags = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW

        print(f"Starting recording: {self.output_filename}")
        
        self.process = subprocess.Popen(
            cmd, 
            stdin=subprocess.PIPE, 
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
            startupinfo=startupinfo,
            creationflags=creationflags
        )
        self.is_recording = True
        
        self.stderr_thread = threading.Thread(target=self._drain_stderr, daemon=True)
        self.stderr_thread.start()

    def stop_recording(self):
        if not self.is_recording or not self.process:
            return

        print("\nStopping recording...")
        self.is_recording = False
        
        try:
            # For DShow, sending 'q' to stdin is the most reliable graceful stop
            if self.process and self.process.stdin:
                try:
                    self.process.stdin.write(b'q')
                    self.process.stdin.flush()
                except (BrokenPipeError, OSError):
                    pass
            
            print("Waiting for FFmpeg to finalize file...")
            self.process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            print("Force killing FFmpeg (timed out)...")
            self.process.kill()
        except Exception as e:
            print(f"Error stopping: {e}")
            if self.process:
                self.process.kill()
        
        self.process = None
        print("Recording stopped.")

if __name__ == "__main__":
    rec = ScreenRecorder("test_rec_final.mp4")
    rec.start_recording()
    print("Recording for 5 seconds... Make sure audio is playing!")
    time.sleep(5)
    rec.stop_recording()

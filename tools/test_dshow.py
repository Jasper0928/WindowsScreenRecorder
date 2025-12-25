import subprocess
import time
import os

def test_dshow_recording():
    output_filename = "test_dshow.mp4"
    # Using the devices found in your system
    cmd = [
        "ffmpeg", "-y",
        "-f", "dshow", "-i", 'video=screen-capture-recorder:audio=virtual-audio-capturer',
        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        output_filename
    ]
    
    print(f"Starting test recording (10 seconds) using DShow...")
    print(f"Command: {' '.join(cmd)}")
    
    # Start process in a new group so we can send CTRL_C or close gracefully
    process = subprocess.Popen(
        cmd, 
        stdin=subprocess.PIPE,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
    )
    
    try:
        time.sleep(10)
    except KeyboardInterrupt:
        pass
        
    print("Stopping...")
    # For DShow, 'q' is the best way to stop gracefully
    if process.stdin:
        process.stdin.write(b'q')
        process.stdin.flush()
    
    try:
        process.wait(timeout=5)
    except:
        process.kill()
        
    print(f"Finished. Please check {output_filename}")

if __name__ == "__main__":
    test_dshow_recording()

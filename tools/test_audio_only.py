import soundcard as sc
import numpy as np
import subprocess
import time

def test_audio_capture():
    try:
        # Get default speaker
        speaker = sc.default_speaker()
        print(f"Default speaker: {speaker.name} ({speaker.id})")
        
        # Get loopback mic for this speaker
        # In soundcard, speaker objects have an 'id' that maps to a loopback mic id
        # but sometimes we need to search for it.
        
        mics = sc.all_microphones(include_loopback=True)
        loopback_mic = None
        for mic in mics:
            if mic.isloopback and speaker.name in mic.name:
                loopback_mic = mic
                break
        
        if not loopback_mic:
            # Fallback: find any loopback
            for mic in mics:
                if mic.isloopback:
                    loopback_mic = mic
                    break
        
        if not loopback_mic:
            print("No loopback microphone found!")
            return

        print(f"Using loopback mic: {loopback_mic.name} ({loopback_mic.id})")
        
        SAMPLE_RATE = 44100
        cmd = [
            "ffmpeg", "-y",
            "-f", "s16le", "-ar", str(SAMPLE_RATE), "-ac", "2", "-i", "pipe:0",
            "test_audio.mp3"
        ]
        
        process = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        
        print("Recording audio for 5 seconds... (Please play some sound!)")
        with loopback_mic.recorder(samplerate=SAMPLE_RATE) as mic:
            start_time = time.time()
            while time.time() - start_time < 5:
                data = mic.record(numframes=int(SAMPLE_RATE * 0.1))
                data_clamped = np.clip(data, -1.0, 1.0)
                pcm_data = (data_clamped * 32767).astype(np.int16)
                process.stdin.write(pcm_data.tobytes())
        
        process.stdin.close()
        process.wait()
        print("Done. Check test_audio.mp3")

    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_audio_capture()

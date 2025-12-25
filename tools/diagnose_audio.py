import soundcard as sc
import numpy as np
import time

def diagnose_audio():
    print("--- Audio Device Diagnosis ---")
    speaker = sc.default_speaker()
    print(f"Default Speaker: {speaker.name} (ID: {speaker.id})")
    
    mics = sc.all_microphones(include_loopback=True)
    print(f"\nFound {len(mics)} microphones (including loopback):")
    
    loopback_candidates = []
    for mic in mics:
        status = "[LOOPBACK]" if mic.isloopback else "[STANDARD]"
        print(f" - {status} {mic.name} (ID: {mic.id})")
        if mic.isloopback:
            loopback_candidates.append(mic)
            
    print(f"\nIdentifying best loopback candidate for '{speaker.name}'...")
    best_mic = None
    for mic in loopback_candidates:
        if speaker.name in mic.name:
            best_mic = mic
            print(f"Found match: {mic.name}")
            break
            
    if not best_mic and loopback_candidates:
        best_mic = loopback_candidates[0]
        print(f"No name match, falling back to first loopback: {best_mic.name}")
        
    if not best_mic:
        print("CRITICAL: No loopback device found at all!")
        return

    print(f"\n--- Testing Capture on: {best_mic.name} ---")
    SAMPLE_RATE = 44100
    try:
        with best_mic.recorder(samplerate=SAMPLE_RATE) as mic:
            print("Recorder opened successfully. Capturing 2 seconds of data...")
            data = mic.record(numframes=SAMPLE_RATE * 2)
            volume = np.max(np.abs(data))
            print(f"Capture completed. Max volume detected: {volume:.4f}")
            if volume < 0.0001:
                print("WARNING: Captured data is silent (all zeros or near zero).")
            else:
                print("SUCCESS: Audio data captured with volume!")
    except Exception as e:
        print(f"ERROR during capture test: {e}")

if __name__ == "__main__":
    diagnose_audio()

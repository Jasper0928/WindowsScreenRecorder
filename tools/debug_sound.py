import soundcard as sc

try:
    print("Microphones (default):")
    for mic in sc.all_microphones():
        print(f" - {mic.name} (id: {mic.id})")

    print("\nMicrophones (include_loopback=True):")
    for mic in sc.all_microphones(include_loopback=True):
        print(f" - {mic.name} (id: {mic.id})")

except Exception as e:
    print(f"Error: {e}")

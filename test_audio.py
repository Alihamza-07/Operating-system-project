import pyaudio
import wave

# Test if audio recording works
try:
    p = pyaudio.PyAudio()
    print("Audio devices found:")
    for i in range(p.get_device_count()):
        info = p.get_device_info_by_index(i)
        print(f"  {i}: {info['name']} (Input: {info['maxInputChannels'] > 0})")
    
    default_input = p.get_default_input_device_info()
    print(f"\nDefault input device: {default_input['name']}")
    
    p.terminate()
    print("\n✅ Audio system is working!")
    
except Exception as e:
    print(f"\n❌ Audio error: {e}")
    print("\nTroubleshooting steps:")
    print("1. Make sure microphone is connected")
    print("2. Check microphone permissions in Windows Settings")
    print("3. Try reinstalling PyAudio: pip install --force-reinstall pyaudio")

input("\nPress Enter to exit...")
import sounddevice as sd
import queue
import numpy as np
import wave
from scipy.io.wavfile import write

# Configure audio settings
samplerate = 44100  # Sample rate (samples per second)
channels = 1        # Mono recording
device = 3          # Use the specific device ID found in step 1

q = queue.Queue()

def callback(indata, frames, time, status):
    """This is called (from a separate thread) for each audio block"""
    if status:
        print(status)
    q.put(indata.copy())

try:
    # Open the audio stream
    with sd.InputStream(samplerate=samplerate, 
                         channels=channels, 
                         device=device, 
                         callback=callback):
        print("Recording... Press Ctrl+C to stop.")
        
        # Collect audio data
        frames = []
        while True:
            # Get data from the queue
            data = q.get()
            frames.append(data)
            
except KeyboardInterrupt:
    print("Recording stopped.")
except Exception as e:
    print(f"Error: {e}")

# Convert list of arrays to a single numpy array
if frames:
    recording = np.concatenate(frames, axis=0)
    
    # Save the audio to a WAV file
    output_filename = "test_recording.wav"
    write(output_filename, samplerate, recording)
    print(f"Audio saved to {output_filename}")
else:
    print("No audio data recorded.")
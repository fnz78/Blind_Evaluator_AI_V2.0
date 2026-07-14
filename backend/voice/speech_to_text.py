import queue
import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel
import time
import threading

# ============================================
# CONFIGURATION
# ============================================

# Microphone device index (1 is usually headset, change if needed)
MICROPHONE_DEVICE_INDEX = 1

# Model size: "tiny" (fastest), "base" (recommended), "small" (best accuracy)
MODEL_SIZE = "base"

# Listen duration in seconds
LISTEN_DURATION = 3.5

# ============================================
# GLOBAL STATE
# ============================================

audio_queue = queue.Queue()
model = None
is_recording = False

# ============================================
# LOAD MODEL (ONCE AT STARTUP)
# ============================================

def load_model():
    """Load Faster-Whisper model - called once"""
    global model
    print(" Loading Faster-Whisper model...")
    try:
        model = WhisperModel(
            MODEL_SIZE,
            device="cpu",
            compute_type="int8",  # int8 = faster, float16 = more accurate
            cpu_threads=4,
            num_workers=1
        )
        print("Model loaded successfully!")
        return True
    except Exception as e:
        print(f" Failed to load model: {e}")
        return False

# ============================================
# AUDIO CALLBACK
# ============================================

def audio_callback(indata, frames, time, status):
    """Called for each audio chunk from microphone"""
    if status:
        # Ignore normal status messages, only print errors
        if "input overflow" not in str(status):
            print(f" Audio status: {status}")
    audio_queue.put(indata.copy())

# ============================================
# MAIN LISTEN FUNCTION
# ============================================

def listen():
    """
    Listen to microphone and transcribe using Faster-Whisper
    Returns: transcribed text in lowercase
    """
    global model, is_recording
    
    # Load model if not loaded
    if model is None:
        if not load_model():
            return ""
    
    print("\n Listening...")
    
    # Recording buffer
    recording = []
    
    try:
        # Open microphone stream
        with sd.InputStream(
            samplerate=16000,
            blocksize=int(16000 * 0.1),  # 100ms blocks
            device=MICROPHONE_DEVICE_INDEX,
            dtype=np.float32,
            channels=1,
            callback=audio_callback
        ):
            # Record for specified duration
            start_time = time.time()
            while (time.time() - start_time) < LISTEN_DURATION:
                try:
                    # Get audio data from queue
                    data = audio_queue.get(timeout=0.1)
                    if len(data.shape) > 1:
                        data = data.flatten()
                    recording.extend(data)
                except queue.Empty:
                    continue
                    
    except Exception as e:
        print(f" Microphone error: {e}")
        print("Tip: Try changing MICROPHONE_DEVICE_INDEX in speech_to_text.py")
        return ""
    
    # Check if we captured any audio
    if len(recording) == 0:
        print(" No audio captured")
        return ""
    
    # Convert to numpy array
    audio_array = np.array(recording, dtype=np.float32)
    
    # Check if audio has enough energy (not just silence)
    energy = np.mean(np.abs(audio_array))
    if energy < 0.005:
        print(" Only silence detected")
        return ""
    
    # Transcribe using Faster-Whisper
    try:
        segments, info = model.transcribe(
            audio_array,
            beam_size=5,              # Higher = more accurate, slower
            language="en",            # English only
            vad_filter=True,          # Voice activity detection
            vad_parameters=dict(
                min_silence_duration_ms=500  # Stop after 0.5s silence
            )
        )
        
        # Combine all segments
        result_text = ""
        for segment in segments:
            result_text += segment.text + " "
        
        result_text = result_text.lower().strip()
        
        if result_text:
            print(f" You said: {result_text}")
        else:
            print(" No speech recognized")
        
        return result_text
        
    except Exception as e:
        print(f" Transcription error: {e}")
        return ""

# ============================================
# TRANSCRIBE FILE
# ============================================

def transcribe_file(file_path: str):
    """
    Transcribe audio from a file path using Faster-Whisper
    Returns: transcribed text in lowercase
    """
    global model
    
    # Load model if not loaded
    if model is None:
        if not load_model():
            return ""
    
    print(f"\n Transcribing file: {file_path}...")
    
    try:
        segments, info = model.transcribe(
            file_path,
            beam_size=5,              # Higher = more accurate, slower
            language="en",            # English only
            vad_filter=True,          # Voice activity detection
            vad_parameters=dict(
                min_silence_duration_ms=500
            )
        )
        
        # Combine all segments
        result_text = ""
        for segment in segments:
            result_text += segment.text + " "
        
        result_text = result_text.lower().strip()
        
        if result_text:
            print(f" Recognized from file: {result_text}")
        else:
            print(" No speech recognized from file")
        
        return result_text
        
    except Exception as e:
        print(f" Transcription error (file): {e}")
        return ""

# ============================================
# TEST FUNCTION (Run directly to test)
# ============================================

if __name__ == "__main__":
    print("=" * 50)
    print(" Testing Faster-Whisper Speech Recognition")
    print("=" * 50)
    print("Speak clearly into your headset microphone...")
    print("Say 'stop' to exit\n")
    
    load_model()
    
    while True:
        result = listen()
        if result:
            print(f"✓ Recognized: {result}")
            if "stop" in result:
                print("\n Goodbye!")
                break 
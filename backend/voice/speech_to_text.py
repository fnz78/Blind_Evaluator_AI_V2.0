import queue
import os
import shutil
import subprocess
import tempfile
import numpy as np
from faster_whisper import WhisperModel
import time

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
last_stt_error = ""

# ============================================
# LOAD MODEL (ONCE AT STARTUP)
# ============================================

def load_model():
    """Load Faster-Whisper model - called once"""
    global model, last_stt_error
    print(" Loading Faster-Whisper model...")
    try:
        model_kwargs = dict(
            device="cpu",
            compute_type="int8",  # int8 = faster, float16 = more accurate
            cpu_threads=4,
            num_workers=1
        )
        # On Linux/cloud containers, ensure a writable model cache directory
        hf_home = os.getenv("HF_HOME")
        if hf_home:
            model_kwargs["download_root"] = os.path.join(hf_home, "hub")
            os.makedirs(model_kwargs["download_root"], exist_ok=True)
        model = WhisperModel(MODEL_SIZE, **model_kwargs)
        last_stt_error = ""
        print("Model loaded successfully!")
        return True
    except Exception as e:
        last_stt_error = f"Model load failed: {e}"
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
        import sounddevice as sd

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
    global model, last_stt_error
    last_stt_error = ""
    
    # Load model if not loaded
    if model is None:
        if not load_model():
            return ""
    
    print(f"\n Transcribing file: {file_path}...")
    wav_path = ""
    target_path = file_path

    # Convert browser audio (e.g., .webm/.ogg/.mp4) to 16 kHz mono 16-bit PCM WAV if ffmpeg is available
    audio_input = file_path
    if shutil.which("ffmpeg"):
        try:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp_wav:
                wav_path = tmp_wav.name
            proc = subprocess.run(
                ["ffmpeg", "-y", "-i", file_path, "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", wav_path],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                timeout=30
            )
            if proc.returncode == 0 and os.path.exists(wav_path) and os.path.getsize(wav_path) > 0:
                target_path = wav_path
            else:
                print(f" ffmpeg conversion warning: {proc.stderr.decode(errors='ignore')[:300]}")
        except Exception as conv_err:
            print(f" ffmpeg conversion skipped: {conv_err}")

    # Load WAV directly via Python's built-in `wave` module into float32 numpy array
    # (bypasses PyAV `av.open(..., metadata_errors=...)` version mismatch bugs!)
    if target_path.lower().endswith(".wav"):
        try:
            import wave
            with wave.open(target_path, "rb") as wf:
                if wf.getnchannels() == 1 and wf.getsampwidth() == 2 and wf.getframerate() == 16000:
                    raw = wf.readframes(wf.getnframes())
                    audio_input = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
                else:
                    audio_input = target_path
        except Exception as wav_err:
            print(f" WAV direct load skipped: {wav_err}")
            audio_input = target_path
    else:
        audio_input = target_path
    
    try:
        segments, info = model.transcribe(
            audio_input,
            beam_size=5,              # Higher = more accurate, slower
            language="en",            # English only
            vad_filter=False          # Avoid stripping short 1-2 word voice commands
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
        last_stt_error = f"Transcription failed: {e}"
        print(f" Transcription error (file): {e}")
        return ""
    finally:
        if wav_path and os.path.exists(wav_path):
            try:
                os.remove(wav_path)
            except OSError:
                pass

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
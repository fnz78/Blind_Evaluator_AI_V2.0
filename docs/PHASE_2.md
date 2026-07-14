# Blind Evaluator AI — Phase 2

# Offline Voice Infrastructure Engine

---

# PURPOSE

Phase 2 builds the core offline voice communication system for the Blind Evaluator AI.

This phase allows:

- blind teacher voice interaction
- offline speech recognition
- offline voice feedback
- continuous listening loop
- accessibility-focused command execution

---

# FEATURES

✅ Offline speech-to-text using Vosk  
✅ Offline text-to-speech using pyttsx3  
✅ Continuous voice assistant loop  
✅ Indian English speech model support  
✅ Accessibility-friendly spoken feedback  
✅ Microphone integration  
✅ Speaker integration  
✅ Stable audio recovery  

---

# ARCHITECTURE

Teacher Speech
↓
Microphone
↓
Vosk Speech Recognition
↓
Speech-To-Text
↓
Voice Command Processing
↓
System Response
↓
pyttsx3 Speech Engine
↓
Speaker Output

---

# FOLDER STRUCTURE

`	ext
backend/voice/

├── speech_to_text.py
├── text_to_speech.py
├── local_voice_assistant.py
`
REQUIREMENTS
pip install vosk
pip install sounddevice
pip install pyttsx3
MODEL USED

Indian English Model:

models/vosk-model
TESTING

Run:

python -m backend.voice.local_voice_assistant
TEST COMMANDS

Say:

next
repeat
help
stop
EXPECTED OUTPUT
Moved to question 2
Repeating question 2
Available commands are next previous repeat help and stop
Stopping assistant
PHASE 2 STATUS

✅ Voice infrastructure completed
✅ Offline listening completed
✅ Offline speaking completed
✅ Accessibility loop completed


---

# CODE FILES

### backend/voice/speech_to_text.py
`python
import queue
import json

import sounddevice as sd

from vosk import (
    Model,
    KaldiRecognizer
)

# ---------------------------------------------------
# AUDIO QUEUE
# ---------------------------------------------------

audio_queue = queue.Queue()

# ---------------------------------------------------
# LOAD INDIAN ENGLISH MODEL
# ---------------------------------------------------

model = Model(
    "models/vosk-model"
)

# ---------------------------------------------------
# MICROPHONE DEVICE
# ---------------------------------------------------

DEVICE_INDEX = 1

# ---------------------------------------------------
# AUDIO CALLBACK
# ---------------------------------------------------

def callback(indata, frames, time, status):

    if status:

        print(status)

    audio_queue.put(
        bytes(indata)
    )

# ---------------------------------------------------
# MAIN LISTEN FUNCTION
# ---------------------------------------------------

def listen():

    recognizer = KaldiRecognizer(
        model,
        16000
    )

    print("\nListening...\n")

    with sd.RawInputStream(

        samplerate=16000,

        blocksize=8000,

        device=DEVICE_INDEX,

        dtype="int16",

        channels=1,

        callback=callback

    ):

        while True:

            data = audio_queue.get()

            if recognizer.AcceptWaveform(data):

                result = json.loads(

                    recognizer.Result()

                )

                text = result.get(
                    "text",
                    ""
                )

                print(
                    f"You said: {text}"
                )

                if text.strip():

                    return (
                        text
                        .lower()
                        .strip()
                    )
`

### backend/voice/text_to_speech.py
`python
import pyttsx3
import time

def speak(text):

    try:

        # CREATE NEW ENGINE EVERY TIME

        engine = pyttsx3.init('sapi5')

        voices = engine.getProperty('voices')

        engine.setProperty(
            'voice',
            voices[1].id
        )

        engine.setProperty(
            'rate',
            120
        )

        engine.setProperty(
            'volume',
            1.0
        )

        print(f"System: {text}")

        engine.say(text)

        engine.runAndWait()

        engine.stop()

        time.sleep(1)

        print("System finished speaking")

    except Exception as e:

        print("TTS ERROR:", e)
`

### backend/voice/local_voice_assistant.py
`python
import time

from backend.voice.speech_to_text import (
    listen
)

from backend.voice.text_to_speech import (
    speak
)

from backend.voice.intent_engine import (
    detect_intent
)


def start_assistant():

    current_question = 1

    speak(
        "Blind Evaluator AI system ready"
    )

    while True:

        speak(
            "Listening for your command"
        )

        command = listen()

        print(
            f"Teacher said: {command}"
        )

        intent = detect_intent(
            command
        )

        # --------------------------------
        # NEXT
        # --------------------------------

        if intent == "next":

            current_question += 1

            response = (

                f"Moved to question "

                f"{current_question}"

            )

        # --------------------------------
        # PREVIOUS
        # --------------------------------

        elif intent == "previous":

            if current_question > 1:

                current_question -= 1

            response = (

                f"Moved to question "

                f"{current_question}"

            )

        # --------------------------------
        # REPEAT
        # --------------------------------

        elif intent == "repeat":

            response = (

                f"Repeating question "

                f"{current_question}"

            )

        # --------------------------------
        # HELP
        # --------------------------------

        elif intent == "help":

            response = (

                "Available commands are "

                "next " "previous " "repeat "

                "help " "and " "stop"

            )

        # --------------------------------
        # STOP
        # --------------------------------

        elif intent == "stop":

            response = (

                "Stopping voice assistant"

            )

            speak(response)

            break

        # --------------------------------
        # UNKNOWN
        # --------------------------------

        else:

            response = (

                "Command not recognized.Please repeat your command"

            )

        print(
            f"System: {response}"
        )

        speak(response)

        time.sleep(0.5)


if __name__ == "__main__":

    start_assistant()
`

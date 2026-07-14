import pyttsx3
import time

engine = pyttsx3.init('sapi5')

voices = engine.getProperty('voices')

engine.setProperty(
    'voice',
    voices[1].id
)

engine.setProperty('rate', 120)

engine.setProperty('volume', 1.0)

engine.say(
    "Blind Evaluator AI system is ready"
)

engine.runAndWait()

time.sleep(1)

print("TTS completed")
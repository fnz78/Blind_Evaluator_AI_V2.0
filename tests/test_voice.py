from backend.voice.speech_to_text import (
    listen
)

from backend.voice.text_to_speech import (
    speak
)


while True:

    text = listen()

    speak(text)

    if text == "stop":

        break
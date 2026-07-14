from backend.voice.speech_to_text import listen

from backend.voice.text_to_speech import speak

print("Speak now")

command = listen()

print(command)

speak("I heard your command")
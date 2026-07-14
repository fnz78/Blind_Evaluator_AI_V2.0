from backend.voice.text_to_speech import speak

while True:

    text = input("Enter text: ")

    speak(text)
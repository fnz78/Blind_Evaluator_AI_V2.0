from backend.voice.speech_to_text import listen

while True:

    text = listen()

    print("RECOGNIZED:", text)
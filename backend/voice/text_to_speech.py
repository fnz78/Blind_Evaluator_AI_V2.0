import time

active_engine = None

def speak(text, rate=None, volume=None):
    global active_engine
    try:
        import pyttsx3

        # If there is already an active engine, try to stop it first
        if active_engine is not None:
            try:
                active_engine.stop()
            except:
                pass
                
        # CREATE NEW ENGINE EVERY TIME (sapi5 for Windows, fallback to default for Linux cloud)
        try:
            engine = pyttsx3.init('sapi5')
        except Exception:
            engine = pyttsx3.init()
            
        active_engine = engine
        
        voices = engine.getProperty('voices')
        
        # Set female voice (index 1 is usually female)
        try:
            engine.setProperty('voice', voices[1].id)  # Female voice
        except:
            # Fallback to default if female not available
            engine.setProperty('voice', voices[0].id)
        
        if rate is not None:
            engine.setProperty('rate', rate)
        else:
            engine.setProperty('rate', 120)
            
        if volume is not None:
            engine.setProperty('volume', volume)
        else:
            engine.setProperty('volume', 1.0)

        print(f"System: {text}")

        engine.say(text)
        engine.runAndWait()

        # Clear global active engine if we are done
        if active_engine == engine:
            active_engine = None

        engine.stop()

        # ============================================
        # FIX: Release memory to prevent TTS error
        # ============================================
        
        del engine  # ← THIS FIXES THE MEMORY ERROR

        time.sleep(0.5)

        print("System finished speaking")

    except Exception as e:
        print("TTS ERROR:", e)
        active_engine = None


def stop_speaking():
    global active_engine
    if active_engine is not None:
        try:
            active_engine.stop()
            active_engine = None
            print("Speech stopped/interrupted by user request.")
        except Exception as e:
            print("Error stopping speech:", e)
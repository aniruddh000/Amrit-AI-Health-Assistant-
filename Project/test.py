import pyttsx3
import speech_recognition as sr

# --- TEXT TO SPEECH TEST ---
def test_tts():
    print("Testing Text-to-Speech...")
    engine = pyttsx3.init()
    engine.setProperty('rate', 200)
    engine.setProperty('volume', 1.0)

    voices = engine.getProperty('voices')
    engine.setProperty('voice', voices[0].id)  # change to voices[1].id for male (usually)
    
    engine.say("Hello! Text to speech is working correctly.")
    
    engine.say("This concludes the test.")
    engine.stop()
    print("✅ TTS test completed.\n")


# --- SPEECH RECOGNITION TEST ---
def test_stt():
    print("Testing Speech Recognition...")
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("🎤 Say something...")
        recognizer.adjust_for_ambient_noise(source, duration=0.5)
        audio = recognizer.listen(source)

    try:
        text = recognizer.recognize_google(audio)
        print("✅ You said:", text)
    except sr.UnknownValueError:
        print("❌ Could not understand audio.")
    except sr.RequestError as e:
        print("❌ Could not request results; check your internet connection.", e)


if __name__ == "__main__":
    print("🔊 Voice Module Test Starting...\n")
    test_tts()
    input("Press Enter to test your microphone... ")
    test_stt()
    print("\n🎉 Test finished.")

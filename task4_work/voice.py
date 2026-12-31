"""Optional STT/TTS with typed fallback. Install: pip install SpeechRecognition pyttsx3 pyaudio"""
def listen():
    try:
        import speech_recognition as sr
        r = sr.Recognizer()
        with sr.Microphone() as src:
            audio = r.listen(src, timeout=5, phrase_time_limit=10)
        return r.recognize_google(audio)
    except Exception as e:
        print(f"[voice unavailable: {e}] -> typed fallback")
        return input("Type your question: ")

def speak(text):
    try:
        import pyttsx3
        e = pyttsx3.init(); e.say(text); e.runAndWait()
    except Exception as e:
        print(f"[TTS unavailable: {e}]")

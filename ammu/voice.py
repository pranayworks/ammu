"""Speaking (offline, Windows voices) and listening (microphone -> text)."""
import re
import threading

_lock = threading.Lock()
_engine = None


def speak(text):
    global _engine
    clean = re.sub(r"[*#_`>]", "", text)
    print(f"\nAmmu: {text}\n")
    try:
        import pyttsx3
    except ImportError:
        return
    with _lock:
        if _engine is None:
            _engine = pyttsx3.init()
            _engine.setProperty("rate", 180)
        _engine.say(clean)
        _engine.runAndWait()


class Ears:
    """Listens on the microphone. Uses Google's free speech recognition (needs internet)."""

    def __init__(self):
        import speech_recognition as sr
        self.sr = sr
        self.rec = sr.Recognizer()
        self.rec.pause_threshold = 0.8
        self.mic = sr.Microphone()
        with self.mic as source:
            print("Calibrating microphone for background noise...")
            self.rec.adjust_for_ambient_noise(source, duration=1)

    def listen(self, timeout=None, phrase_limit=15):
        try:
            with self.mic as source:
                audio = self.rec.listen(source, timeout=timeout, phrase_time_limit=phrase_limit)
            return self.rec.recognize_google(audio, language="en-IN")
        except (self.sr.WaitTimeoutError, self.sr.UnknownValueError):
            return ""
        except self.sr.RequestError as e:
            print(f"(Speech service problem: {e})")
            return ""

import speech_recognition as sr
import pyttsx3
import datetime
import webbrowser
import urllib.parse
import time

# ---------- Text to Speech ----------
engine = pyttsx3.init()
engine.setProperty("rate", 175)  # speaking speed

def speak(text: str):
    print("Assistant:", text)
    engine.say(text)
    engine.runAndWait()

# ---------- Speech to Text ----------
recognizer = sr.Recognizer()

def listen() -> str:
    """
    Listens from microphone and converts speech to text.
    Returns recognized text in lowercase, or empty string if not understood.
    """
    with sr.Microphone() as source:
        recognizer.adjust_for_ambient_noise(source, duration=0.6)
        print("\nListening...")
        audio = recognizer.listen(source, timeout=7, phrase_time_limit=7)

    try:
        text = recognizer.recognize_google(audio)
        print("You:", text)
        return text.lower().strip()
    except sr.UnknownValueError:
        speak("Sorry, I didn't catch that.")
        return ""
    except sr.RequestError:
        speak("Speech service is unavailable right now.")
        return ""
    except sr.WaitTimeoutError:
        speak("I didn't hear anything.")
        return ""

# ---------- Helpers ----------
def tell_time():
    now = datetime.datetime.now().strftime("%I:%M %p")
    speak(f"The time is {now}.")

def tell_date():
    today = datetime.date.today().strftime("%A, %d %B %Y")
    speak(f"Today is {today}.")

def web_search(query: str):
    if not query:
        speak("What should I search for?")
        return
    speak(f"Searching the web for {query}.")
    url = "https://www.google.com/search?q=" + urllib.parse.quote_plus(query)
    webbrowser.open(url)

def handle_command(command: str) -> bool:
    """
    Returns True to continue running, False to exit.
    """
    if not command:
        return True

    # Exit commands
    if any(word in command for word in ["exit", "quit", "stop", "bye"]):
        speak("Goodbye!")
        return False

    # Greetings
    if "hello" in command or "hi" in command:
        speak("Hello! How can I help you?")
        return True

    # Predefined responses
    if "your name" in command:
        speak("I am a basic voice assistant written in Python.")
        return True

    if "how are you" in command:
        speak("I'm doing fine! What can I do for you?")
        return True

    # Time / Date
    if "time" in command:
        tell_time()
        return True

    if "date" in command or "day" in command:
        tell_date()
        return True

    # Web search patterns
    triggers = ["search for", "search", "look up", "google", "what is", "who is", "tell me about"]
    for t in triggers:
        if command.startswith(t):
            query = command.replace(t, "", 1).strip()
            web_search(query)
            return True

    # Default fallback
    speak("I can say hello, tell time or date, or search the web. Try saying 'search for Python'.")
    return True

# ---------- Main ----------
def main():
    speak("Voice assistant is ready. Say hello, ask for time or date, or say search for something.")
    speak("Say 'exit' to stop.")

    while True:
        try:
            command = listen()
            if not handle_command(command):
                break
            time.sleep(0.2)
        except KeyboardInterrupt:
            speak("Stopping. Goodbye!")
            break

if __name__ == "__main__":
    main()

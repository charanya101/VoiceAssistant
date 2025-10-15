import speech_recognition as sr
import pyttsx3
import datetime
import wikipedia
import logging
import time
import webbrowser
import os
import random

# Setup logging for errors
logging.basicConfig(
    level=logging.ERROR,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('assistant.log'),
        logging.StreamHandler()
    ]
)

# Initialize the speech recognizer and TTS engine
recognizer = sr.Recognizer()
microphone = sr.Microphone()
tts_engine = pyttsx3.init()

# Set TTS properties
voices = tts_engine.getProperty('voices')
if voices:
    tts_engine.setProperty('voice', voices[0].id)  # First available voice (change index for male/female)
tts_engine.setProperty('rate', 150)  # Speech speed

# Wikipedia setup
wikipedia.set_lang("en")

# Global variables for interaction
error_count = 0
MAX_ERRORS = 3  # Switch to text after this many failures
context = None  # Simple context tracker (e.g., 'search')

def speak(text):
    """Convert text to speech and print for feedback."""
    print(f"Assistant: {text}")
    try:
        tts_engine.say(text)
        tts_engine.runAndWait()
    except Exception as e:
        logging.error(f"TTS error: {e}")
        print(f"TTS failed: {text}")  # Fallback to print

def check_microphone():
    """Test microphone at startup."""
    try:
        with microphone as source:
            recognizer.adjust_for_ambient_noise(source, duration=1)
        speak("Microphone detected. Ready to listen.")
        return True
    except Exception as e:
        logging.error(f"Microphone error: {e}")
        speak("Microphone not detected. Please check your hardware and try again.")
        return False

def listen(offline_fallback=False):
    """Listen for voice input. Supports offline fallback."""
    global error_count
    with microphone as source:
        recognizer.adjust_for_ambient_noise(source, duration=2)  # Improved noise adjustment
        print("Listening... (Say 'Hey Assistant' to wake, or speak a command)")
        try:
            audio = recognizer.listen(source, timeout=5, phrase_time_limit=10)
        except sr.WaitTimeoutError:
            return None  # No speech detected
    
    try:
        # Try Google first (online, accurate)
        text = recognizer.recognize_google(audio).lower()
        error_count = 0  # Reset on success
        print(f"You said: {text}")
        return text
    except sr.UnknownValueError:
        speak("Sorry, I didn't understand that.")
        error_count += 1
        # Offline fallback if enabled
        if offline_fallback:
            try:
                text = recognizer.recognize_sphinx(audio).lower()
                if text:
                    print(f"Offline recognition: {text}")
                    return text
            except:
                pass
        return None
    except sr.RequestError as e:
        logging.error(f"Google API error: {e}")
        speak("Speech service unavailable. Trying offline mode.")
        error_count += 1
        if offline_fallback:
            try:
                text = recognizer.recognize_sphinx(audio).lower()
                if text:
                    print(f"Offline recognition: {text}")
                    return text
            except:
                pass
        return None
    except Exception as e:
        logging.error(f"Recognition error: {e}")
        error_count += 1
        return None

def get_text_input_fallback():
    """Fallback to text input after too many errors."""
    speak("Voice recognition failed multiple times. Type your command below (or 'voice' to switch back).")
    text = input("You: ").lower().strip()
    if text == 'voice':
        global error_count
        error_count = 0
        speak("Switching back to voice mode.")
        return None
    print(f"You typed: {text}")
    return text

def retry_wikipedia_search(query, max_retries=3):
    """Search Wikipedia with retries."""
    for attempt in range(max_retries):
        try:
            summary = wikipedia.summary(query, sentences=2)
            return summary
        except wikipedia.exceptions.DisambiguationError as e:
            logging.warning(f"Disambiguation for '{query}': {e.options[0]}")
            return f"Multiple results for '{query}'. Try '{e.options[0]}'."
        except wikipedia.exceptions.PageError:
            logging.warning(f"No Wikipedia page for '{query}'")
            return None
        except Exception as e:
            logging.error(f"Wikipedia error (attempt {attempt+1}): {e}")
            if attempt < max_retries - 1:
                time.sleep(1)  # Wait before retry
    return None

def handle_command(command):
    """Process the voice/text command with enhanced interaction."""
    global context
    if not command:
        return True
    
    # Wake word check (optional trigger)
    if "hey assistant" in command:
        speak("Yes? How can I help?")
        return True  # Continue listening
    
    # Greetings
    greetings = ["hello", "hi", "hey"]
    if any(g in command for g in greetings):
        responses = [
            "Hello! How can I help you today?",
            "Hi there! What's on your mind?",
            "Greetings! I'm here to assist you."
        ]
        speak(random.choice(responses))
        context = None
        return True
    
    # Time
    time_keywords = ["time", "current time", "what time is it"]
    if any(k in command for k in time_keywords):
        current_time = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The current time is {current_time}.")
        return True
    
    # Date
    date_keywords = ["date", "today's date", "what date is it"]
    if any(k in command for k in date_keywords):
        current_date = datetime.datetime.now().strftime("%B %d, %Y")
        speak(f"Today's date is {current_date}.")
        return True
    
    # Search (Wikipedia or general)
    search_keywords = ["search", "what is", "tell me about", "who is"]
    if any(k in command for k in search_keywords) or context == 'search':
        query = command
        for k in search_keywords:
            query = query.replace(k, "").strip()
        if not query:
            speak("What would you like me to search for?")
            context = 'search'
            return True
        
        # Confirmation prompt
        speak(f"Did you mean to search for '{query}'? Say yes or no.")
        confirmation = listen() or get_text_input_fallback()
        if confirmation and "yes" in confirmation:
            summary = retry_wikipedia_search(query)
            if summary:
                speak(f"Here's what I found about {query}: {summary}")
            else:
                # Fallback to browser
                speak(f"Couldn't find details on {query}. Opening a web search.")
                webbrowser.open(f"https://www.google.com/search?q={query}")
        else:
            speak("Okay, let's try something else.")
        context = None
        return True
    
    # Exit
    exit_keywords = ["exit", "quit", "bye", "goodbye"]
    if any(k in command for k in exit_keywords):
        speak("Goodbye! Have a great day.")
        return False
    
    # Unknown command
    speak("I'm not sure how to handle that. Try 'hello', 'time', 'date', or ask to search for something. Say 'exit' to quit.")
    return True

# Main loop with error handling
if __name__ == "__main__":
    if not check_microphone():
        exit(1)
    
    speak("Enhanced voice assistant started. Say 'Hey Assistant' to wake, or try commands like 'hello', 'what time is it?', or 'search for Python'. Say 'exit' to quit.")
    
    try:
        while True:
            if error_count >= MAX_ERRORS:
                command = get_text_input_fallback()
            else:
                command = listen(offline_fallback=True)  # Enable offline fallback
            
            if command is None and error_count < MAX_ERRORS:
                continue  # Skip empty/failed listens
            
            if not handle_command(command):
                break  # Exit command issued
    
    except KeyboardInterrupt:
        speak("Shutting down. Goodbye!")
    except Exception as e:
        logging.error(f"Unexpected error in main loop: {e}")
        speak("An unexpected error occurred. Shutting down safely.")
    finally:
        tts_engine.stop()
        print("Assistant stopped.")
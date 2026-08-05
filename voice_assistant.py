import os
import sys
import datetime
import webbrowser
import time
import threading
import smtplib
from email.mime.text import MIMEText
import requests

# Import required packages
try:
    import speech_recognition as sr
except ImportError:
    print("Error: speech_recognition library is missing. Install with: pip install speechrecognition")
    sys.exit(1)

try:
    import pyttsx3
except ImportError:
    print("Error: pyttsx3 library is missing. Install with: pip install pyttsx3")
    sys.exit(1)

try:
    import sounddevice as sd
    import wave
    SOUNDDEVICE_AVAILABLE = True
except ImportError:
    SOUNDDEVICE_AVAILABLE = False
    print("Warning: sounddevice or wave library is missing. Voice recording will be limited to text-only mode.")

# Setup text-to-speech
try:
    engine = pyttsx3.init()
    engine.setProperty('rate', 170)
    engine.setProperty('volume', 1.0)
except Exception as e:
    print(f"Warning: Could not initialize text-to-speech engine: {e}")
    engine = None

def speak(text):
    print(f"\n[Jarvis]: {text}")
    if engine:
        engine.say(text)
        engine.runAndWait()

def record_audio_sounddevice(filename="temp_audio.wav", duration=5, sample_rate=16000):
    if not SOUNDDEVICE_AVAILABLE:
        return False
    
    print(f"\n[Listening...] Speak now (recording for {duration} seconds)...")
    audio_frames = []
    
    def callback(indata, frames, time, status):
        audio_frames.append(bytes(indata))
        
    try:
        # Start recording
        with sd.RawInputStream(samplerate=sample_rate, channels=1, dtype='int16', callback=callback):
            sd.sleep(int(duration * 1000))
            
        # Write to WAV file
        with wave.open(filename, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes(b"".join(audio_frames))
        return True
    except Exception as e:
        print(f"Audio capture error: {e}")
        return False

def listen_command():
    r = sr.Recognizer()
    r.dynamic_energy_threshold = True
    
    print("\n--- Input Mode Choice ---")
    print("1. Speak Command (Voice)")
    print("2. Type Command (Text)")
    choice = input("Enter choice (1/2): ").strip()
    
    if choice == "2":
        user_input = input("Type your command: ").strip()
        return user_input

    # Voice mode
    temp_file = "temp_voice_input.wav"
    if record_audio_sounddevice(temp_file):
        try:
            print("[Processing...] Transcribing your speech...")
            with sr.AudioFile(temp_file) as source:
                audio_data = r.record(source)
            query = r.recognize_google(audio_data)
            print(f"[You said]: {query}")
            
            # Delete temp file
            if os.path.exists(temp_file):
                os.remove(temp_file)
                
            return query
        except sr.UnknownValueError:
            speak("I could not understand what you said. Please try again or type the command.")
        except sr.RequestError as e:
            speak(f"Could not reach speech servers: {e}. Please type your command.")
        except Exception as e:
            print(f"Error reading audio: {e}")
        finally:
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except:
                    pass
    else:
        print("Microphone capture failed. Please use text mode instead.")
        user_input = input("Type your command: ").strip()
        return user_input
        
    return None

def fetch_weather(city):
    try:
        url = f"http://wttr.in/{city}?format=%C|%t|%h|%w"
        response = requests.get(url, timeout=5)
        if response.status_code == 200 and "|" in response.text:
            parts = response.text.split("|")
            condition = parts[0].strip().lower()
            temp = parts[1].strip()
            humidity = parts[2].strip()
            wind = parts[3].strip()
            # Clean up wind characters
            wind = wind.encode('ascii', 'ignore').decode('ascii')
            
            report = f"The weather in {city} is currently {condition}. The temperature is {temp}, humidity is {humidity}, and wind speed is {wind}."
            speak(report)
        else:
            speak(f"Sorry, I could not fetch the weather for {city}.")
    except Exception as e:
        speak("I was unable to connect to the weather service right now.")

def fetch_wikipedia(subject):
    try:
        url = f"https://en.wikipedia.org/w/api.php?action=query&list=search&srsearch={subject}&format=json"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            search_data = response.json().get("query", {}).get("search", [])
            if search_data:
                title = search_data[0]["title"]
                summary_url = f"https://en.wikipedia.org/w/api.php?action=query&prop=extracts&exintro=True&explaintext=True&titles={title}&exchars=300&format=json"
                sum_resp = requests.get(summary_url, timeout=5)
                pages = sum_resp.json().get("query", {}).get("pages", {})
                for page_id, page_data in pages.items():
                    extract = page_data.get("extract", "")
                    if extract:
                        speak(extract)
                        return
            speak(f"I couldn't find anything on Wikipedia about {subject}. Opening Google instead.")
            webbrowser.open(f"https://www.google.com/search?q={subject}")
    except Exception as e:
        speak("Wikipedia lookup failed. Opening Google Search instead.")
        webbrowser.open(f"https://www.google.com/search?q={subject}")

def trigger_reminder(task, seconds):
    time.sleep(seconds)
    print(f"\n\n[ALERT] REMINDER: {task}!")
    speak(f"Attention: This is your reminder to {task}!")

def main():
    speak("Hello! I am Jarvis, your basic Python voice assistant. I am ready to help.")
    
    while True:
        query = listen_command()
        if not query:
            continue
            
        query_lower = query.lower().strip()
        
        # 1. Exit condition
        if any(x in query_lower for x in ["exit", "quit", "stop", "bye"]):
            speak("Goodbye! Have a great day.")
            break
            
        # 2. Time
        elif "time" in query_lower:
            time_str = datetime.datetime.now().strftime("%I:%M %p")
            speak(f"The current time is {time_str}.")
            
        # 3. Date
        elif "date" in query_lower:
            date_str = datetime.datetime.now().strftime("%A, %B %d, %Y")
            speak(f"Today is {date_str}.")
            
        # 4. Weather
        elif "weather" in query_lower:
            words = query_lower.split()
            city = "New York"
            if "in" in words:
                idx = words.index("in")
                if idx + 1 < len(words):
                    city = " ".join(words[idx+1:])
            speak(f"Fetching weather for {city}...")
            fetch_weather(city)
            
        # 5. Wikipedia Search / General Knowledge
        elif any(x in query_lower for x in ["who is", "what is", "tell me about"]):
            subject = query_lower
            for x in ["who is", "what is", "tell me about"]:
                subject = subject.replace(x, "")
            subject = subject.strip()
            speak(f"Searching Wikipedia for {subject}...")
            fetch_wikipedia(subject)
            
        # 6. Web Search
        elif "search" in query_lower:
            search_query = query_lower.replace("search", "").replace("for", "").strip()
            speak(f"Opening browser and searching Google for {search_query}...")
            webbrowser.open(f"https://www.google.com/search?q={search_query}")
            
        # 7. Reminder
        elif "remind" in query_lower or "timer" in query_lower:
            # Parse reminder duration
            import re
            match = re.search(r"remind\s+me\s+to\s+(.+?)\s+in\s+(\d+)\s+seconds", query_lower)
            if match:
                task = match.group(1)
                sec = int(match.group(2))
                speak(f"Okay, I will remind you to {task} in {sec} seconds.")
                threading.Thread(target=trigger_reminder, args=(task, sec), daemon=True).start()
            else:
                speak("I didn't catch the format. Try saying 'remind me to wash hands in 10 seconds'.")
                
        # 8. Greeting (Checked after commands to avoid catching queries like 'hi jarvis what is the time')
        elif any(greet in query_lower for greet in ["hello", "hi", "hey"]):
            speak("Hello! How can I help you today?")
            
        # 9. Fallback
        else:
            speak("I heard you, but I do not have a built-in response for that. Opening Google Search instead.")
            webbrowser.open(f"https://www.google.com/search?q={query_lower}")
            
if __name__ == "__main__":
    main()

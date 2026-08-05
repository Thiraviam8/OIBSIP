import os
import json
import re
import time
import datetime
import webbrowser
import threading
import smtplib
from email.mime.text import MIMEText
import requests

# Try to import speech_recognition and pyttsx3. If they fail, assistant will run in text-only mode
try:
    import speech_recognition as sr
    SR_AVAILABLE = True
except ImportError:
    SR_AVAILABLE = False

try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False

# Try to import sounddevice for compiler-free audio capture on Windows
try:
    import sounddevice as sd
    SOUNDDEVICE_AVAILABLE = True
except ImportError:
    SOUNDDEVICE_AVAILABLE = False

# Import winsound for audible alerts on Windows
try:
    import winsound
    WINSOUND_AVAILABLE = True
except ImportError:
    WINSOUND_AVAILABLE = False


class VoiceAssistant:
    def __init__(self, config_path="config.json", status_callback=None, log_callback=None):
        self.config_path = config_path
        self.status_callback = status_callback
        self.log_callback = log_callback
        self.config = {}
        self.load_config()

        # Initialize TTS Engine
        self.tts_engine = None
        if TTS_AVAILABLE:
            try:
                self.tts_engine = pyttsx3.init()
                # Set speaking rate and volume
                self.tts_engine.setProperty('rate', 175)
                self.tts_engine.setProperty('volume', 0.9)
                # Set female voice if available, otherwise default
                voices = self.tts_engine.getProperty('voices')
                if len(voices) > 1:
                    self.tts_engine.setProperty('voice', voices[1].id)  # Often index 1 is female
            except Exception as e:
                self.log(f"Warning: Failed to initialize TTS engine: {e}")
                self.tts_engine = None

        # Initialize Speech Recognizer
        self.recognizer = None
        if SR_AVAILABLE:
            try:
                self.recognizer = sr.Recognizer()
                # Dynamic energy thresholding for varying backgrounds
                self.recognizer.dynamic_energy_threshold = True
            except Exception as e:
                self.log(f"Warning: Speech Recognition system failed to initialize: {e}")
                self.recognizer = None

    def load_config(self):
        """Loads configuration settings from config.json."""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r') as f:
                    self.config = json.load(f)
            except Exception as e:
                self.log(f"Error loading config.json: {e}. Using defaults.")
                self.set_default_config()
        else:
            self.set_default_config()
            self.save_config()

    def set_default_config(self):
        self.config = {
            "user_name": "User",
            "assistant_name": "Jarvis",
            "weather_provider": "wttr",
            "openweathermap_api_key": "",
            "default_city": "New York",
            "smtp_server": "smtp.gmail.com",
            "smtp_port": 587,
            "sender_email": "your_test_email@gmail.com",
            "sender_password": "",
            "custom_commands": {
                "who is your creator": "I was created by a talented programmer as part of the Oasis Infobyte internship project.",
                "what is your purpose": "My purpose is to assist you with tasks like checking the time, performing web searches, giving weather updates, setting reminders, and more.",
                "tell me a joke": "Why do programmers wear glasses? Because they can't C#!",
                "open github": "https://github.com"
            }
        }

    def save_config(self):
        """Saves current configuration to config.json."""
        try:
            with open(self.config_path, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            self.log(f"Error saving config.json: {e}")

    def log(self, message):
        """Logs a message to the callback or prints it safely."""
        if self.log_callback:
            self.log_callback(message)
        else:
            try:
                print(f"[Assistant] {message}")
            except UnicodeEncodeError:
                # Handle Windows console charmap limitations gracefully by stripping non-ASCII characters
                safe_message = message.encode('ascii', 'ignore').decode('ascii')
                print(f"[Assistant] {safe_message}")

    def update_status(self, status):
        """Updates the status via callback."""
        if self.status_callback:
            self.status_callback(status)

    def speak(self, text):
        """Speaks the provided text using pyttsx3."""
        self.log(f"{self.config.get('assistant_name', 'Jarvis')}: {text}")
        if self.tts_engine:
            self.update_status("Speaking...")
            try:
                # To prevent blocking and ensure thread safety in Tkinter, we run in a safe wrapper
                self.tts_engine.say(text)
                self.tts_engine.runAndWait()
            except Exception as e:
                self.log(f"[TTS Error] {e}")
            finally:
                self.update_status("Idle")
        else:
            self.log("(Text-to-speech unavailable)")

    def listen(self):
        """Listens for voice input using sounddevice to capture audio and transcribes it."""
        if not SOUNDDEVICE_AVAILABLE:
            self.log("Speech recognition is unavailable. Please type your command.")
            return None

        # Temp audio file configuration
        filename = "temp_voice_input.wav"
        
        # Query default input device sample rate dynamically to prevent resampling audio distortions
        try:
            device_info = sd.query_devices(kind='input')
            sample_rate = int(device_info['default_samplerate'])
        except Exception:
            sample_rate = 16000  # Fallback
            
        duration = 5  # Record for 5 seconds

        self.update_status("Listening...")
        self.log(f"Listening (recording for {duration} seconds)... Speak now.")
        
        try:
            audio_frames = []
            
            # Callback function to capture audio packets from sounddevice
            def callback(indata, frames, time, status):
                if status:
                    print(f"Status: {status}", flush=True)
                audio_frames.append(bytes(indata))

            # Record raw 16-bit PCM mono stream
            with sd.RawInputStream(samplerate=sample_rate, channels=1, dtype='int16', callback=callback):
                sd.sleep(int(duration * 1000))
            
            self.update_status("Processing...")
            self.log("Transcribing speech...")

            # Save the captured frames to a temporary WAV file
            with wave.open(filename, 'wb') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)  # 2 bytes per sample for 16-bit
                wf.setframerate(sample_rate)
                wf.writeframes(b"".join(audio_frames))

            # Process the WAV file using SpeechRecognition AudioFile source (requires zero compiler setup)
            if not SR_AVAILABLE:
                self.log("SpeechRecognition library is missing.")
                return None

            with sr.AudioFile(filename) as source:
                audio_data = self.recognizer.record(source)

            # Transcribe via Google Web Speech API (keyless)
            query = self.recognizer.recognize_google(audio_data)
            self.log(f"You said: {query}")
            
            # Clean up temp file
            if os.path.exists(filename):
                try:
                    os.remove(filename)
                except:
                    pass
                    
            return query

        except sr.UnknownValueError:
            self.log("Google Speech Recognition could not understand the audio.")
            self.speak("I'm sorry, I couldn't understand that. Could you please repeat it?")
            return None
        except sr.RequestError as e:
            self.log(f"Google Speech Recognition service request error: {e}")
            self.speak("I am having trouble reaching the speech recognition servers.")
            return None
        except Exception as e:
            self.log(f"Error during audio capture or transcription: {e}")
            return None
        finally:
            self.update_status("Idle")

    def process_command(self, query):
        """Parses the natural language query and performs corresponding action."""
        if not query:
            return

        query_lower = query.lower().strip()
        assistant_name = self.config.get("assistant_name", "Jarvis").lower()
        
        # Remove assistant name prefix if user addresses the assistant (e.g., "Jarvis, what is the time?")
        if query_lower.startswith(assistant_name):
            query_lower = re.sub(rf"^{assistant_name}[,\s]*", "", query_lower)

        # 1. GREETING INTENT
        if any(greet in query_lower for greet in ["hello", "hi", "hey", "greetings", "wake up"]):
            user_name = self.config.get("user_name", "User")
            hour = datetime.datetime.now().hour
            if 0 <= hour < 12:
                greeting = f"Good morning, {user_name}!"
            elif 12 <= hour < 18:
                greeting = f"Good afternoon, {user_name}!"
            else:
                greeting = f"Good evening, {user_name}!"
            self.speak(f"{greeting} I am {self.config.get('assistant_name', 'Jarvis')}. How can I assist you today?")
            return

        # 2. CUSTOM COMMANDS INTENT (Checked early to override broad matches)
        custom_commands = self.config.get("custom_commands", {})
        for cmd_trigger, cmd_action in custom_commands.items():
            if cmd_trigger.lower() in query_lower:
                # Custom commands can either be text replies or website URLs
                if cmd_action.startswith("http://") or cmd_action.startswith("https://"):
                    self.speak(f"Opening custom link for {cmd_trigger}...")
                    webbrowser.open(cmd_action)
                else:
                    self.speak(cmd_action)
                return

        # 3. TIME INTENT
        if any(x in query_lower for x in ["time", "current time", "what time"]):
            now = datetime.datetime.now()
            time_str = now.strftime("%I:%M %p")
            self.speak(f"The current time is {time_str}.")
            return

        # 3. DATE INTENT
        if any(x in query_lower for x in ["date", "today's date", "what day", "what is today"]):
            now = datetime.datetime.now()
            date_str = now.strftime("%A, %B %d, %Y")
            self.speak(f"Today is {date_str}.")
            return

        # 4. WEATHER INTENT
        # Patterns: "weather in london", "how is the weather of tokyo", "weather new york"
        weather_match = re.search(r"(?:weather|temperature|forecast)(?:\s+in|\s+of)?\s+([a-zA-Z\s]+)", query_lower)
        if weather_match:
            city = weather_match.group(1).strip()
            self.fetch_and_report_weather(city)
            return
        elif "weather" in query_lower:
            # Check for default city from config
            city = self.config.get("default_city", "New York")
            self.fetch_and_report_weather(city)
            return

        # 5. REMINDER INTENT
        # Pattern: "remind me to buy groceries in 10 seconds", "set a reminder for 5 minutes to study"
        # Let's support both formats:
        # A: "remind me to [task] in [duration] [units]"
        remind_a = re.search(r"(?:remind\s+me\s+to|set\s+a\s+reminder\s+to)\s+(.+?)\s+in\s+(\d+)\s+(second|seconds|minute|minutes|hour|hours)", query_lower)
        # B: "set a reminder for (\d+) (seconds|minutes) to (.*)"
        remind_b = re.search(r"(?:set\s+a\s+reminder\s+for)\s+(\d+)\s+(second|seconds|minute|minutes|hour|hours)\s+to\s+(.+)", query_lower)

        if remind_a:
            task = remind_a.group(1).strip()
            duration = int(remind_a.group(2))
            unit = remind_a.group(3)
            self.setup_reminder(task, duration, unit)
            return
        elif remind_b:
            duration = int(remind_b.group(1))
            unit = remind_b.group(2)
            task = remind_b.group(3).strip()
            self.setup_reminder(task, duration, unit)
            return
        elif "reminder" in query_lower or "remind" in query_lower:
            self.speak("How many seconds or minutes should I set the reminder for, and what should I remind you to do?")
            return

        # 6. EMAIL INTENT
        # Pattern: "send email to example@domain.com"
        email_match = re.search(r"(?:send\s+(?:an\s+)?email\s+to|email\s+to)\s+([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})", query_lower)
        if email_match:
            recipient = email_match.group(1).strip()
            self.speak(f"What is the subject of the email?")
            # We will handle interactive prompts if running, otherwise log
            # Since this can block or need user typing, we'll prompt the user via voice/text log.
            # In a GUI system, we can provide a callback or pop up an email dialogue.
            # For simplicity of voice command, let's ask the user to say or type the subject, or use dummy content for voice command.
            self.speak(f"Creating email to {recipient}. Please use the GUI or console to type the email details if needed, or I will use a test template.")
            self.send_smtp_email(recipient, "Voice Assistant Alert", "This is an email sent via your Python Voice Assistant.")
            return

        # 7. WEB SEARCH INTENT
        # Patterns: "search for python tutorials", "google quantum computing", "search machine learning"
        search_match = re.search(r"(?:search\s+for|google|search|look\s+up)\s+(.+)", query_lower)
        if search_match:
            search_query = search_match.group(1).strip()
            self.speak(f"Searching the web for {search_query}...")
            url = f"https://www.google.com/search?q={search_query}"
            webbrowser.open(url)
            return

        # 8. GENERAL KNOWLEDGE INTENT (QA)
        # Patterns: "what is photosynthesis", "who is Albert Einstein", "tell me about black holes"
        qa_match = re.search(r"(?:what\s+is|who\s+is|tell\s+me\s+about|define)\s+(.+)", query_lower)
        if qa_match:
            subject = qa_match.group(1).strip()
            self.fetch_wikipedia_summary(subject)
            return


        # 10. NO MATCH FALLBACK
        self.speak("I'm not sure how to help with that. I can search the web, tell you the time, check the weather, set reminders, or answer general knowledge questions. Would you like me to search the web for your query?")
        
    def fetch_and_report_weather(self, city):
        """Fetches weather from OpenWeatherMap or wttr.in and speaks the result."""
        provider = self.config.get("weather_provider", "wttr").lower()
        api_key = self.config.get("openweathermap_api_key", "").strip()

        if provider == "openweathermap" and api_key:
            self.log(f"Fetching weather for {city} via OpenWeatherMap...")
            try:
                url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
                response = requests.get(url, timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    temp = data["main"]["temp"]
                    humidity = data["main"]["humidity"]
                    desc = data["weather"][0]["description"]
                    wind = data["wind"]["speed"]
                    report = f"The weather in {city} is currently {desc}. The temperature is {temp:.1f}°C, humidity is {humidity}%, and wind speed is {wind} meters per second."
                    self.speak(report)
                elif response.status_code == 404:
                    self.speak(f"Sorry, I could not find the city {city}.")
                else:
                    self.log(f"OpenWeatherMap returned status code {response.status_code}")
                    self.fetch_wttr_weather(city)  # Fallback
            except Exception as e:
                self.log(f"Error fetching from OpenWeatherMap: {e}. Trying fallback wttr.in.")
                self.fetch_wttr_weather(city)
        else:
            self.fetch_wttr_weather(city)

    def fetch_wttr_weather(self, city):
        """Keyless wttr.in weather fetch fallback."""
        self.log(f"Fetching weather for {city} via wttr.in...")
        try:
            # We request condition (%C), temperature (%t), humidity (%h), wind (%w)
            url = f"http://wttr.in/{city}?format=%C|%t|%h|%w"
            response = requests.get(url, timeout=5)
            if response.status_code == 200 and "|" in response.text:
                parts = response.text.split("|")
                condition = parts[0].strip().lower()
                temp = parts[1].strip()
                humidity = parts[2].strip()
                wind = parts[3].strip()
                report = f"The weather in {city} is currently {condition}. The temperature is {temp}, humidity is {humidity}, and wind speed is {wind}."
                # Clean wttr.in responses from non-ascii characters (like wind arrows) to prevent console print errors on Windows
                report = report.encode('ascii', 'ignore').decode('ascii')
                self.speak(report)
            else:
                self.speak(f"Sorry, I could not fetch the weather for {city} from wttr.in.")
        except Exception as e:
            self.log(f"wttr.in fetch error: {e}")
            self.speak("Sorry, I'm having trouble connecting to weather services right now.")

    def setup_reminder(self, task, duration, unit):
        """Calculates duration in seconds and spawns reminder thread."""
        multiplier = 1
        if "minute" in unit:
            multiplier = 60
        elif "hour" in unit:
            multiplier = 3600

        total_seconds = duration * multiplier
        self.speak(f"Okay, I've set a reminder to {task} in {duration} {unit}.")
        
        # Start reminder daemon thread
        t = threading.Thread(target=self.reminder_thread, args=(total_seconds, task), daemon=True)
        t.start()

    def reminder_thread(self, seconds, task):
        """Sleeps and triggers visual and audible alert."""
        time.sleep(seconds)
        self.log(f"[ALERT] Reminder: {task}!")
        self.speak(f"Attention: This is your reminder to {task}!")
        
        # Trigger system sounds (Windows Beep)
        if WINSOUND_AVAILABLE:
            for _ in range(3):
                winsound.Beep(1200, 300)
                time.sleep(0.1)

    def send_smtp_email(self, recipient, subject, body):
        """Sends an email via SMTP, falling back to writing to a file if credentials are not configured."""
        sender_email = self.config.get("sender_email", "")
        sender_password = self.config.get("sender_password", "")
        smtp_server = self.config.get("smtp_server", "smtp.gmail.com")
        smtp_port = self.config.get("smtp_port", 587)

        # Check if email credentials are set up
        if not sender_email or not sender_password or "your_test_email" in sender_email or sender_password == "":
            # Fallback Mock Mode: Create file to show capability without blocking user
            mock_filename = "mock_emails.txt"
            self.log("SMTP credentials are not configured in config.json.")
            self.log(f"Mock Mode: Writing email details to '{mock_filename}'...")
            
            try:
                with open(mock_filename, "a") as f:
                    f.write(f"--- EMAIL SENT AT {datetime.datetime.now()} ---\n")
                    f.write(f"To: {recipient}\n")
                    f.write(f"Subject: {subject}\n")
                    f.write(f"Body: {body}\n")
                    f.write("-----------------------------------------\n\n")
                self.speak(f"Email sent in Mock Mode! The email details have been saved to {mock_filename} in the project folder.")
            except Exception as e:
                self.log(f"Failed to write mock email: {e}")
                self.speak("I failed to log the email in Mock Mode.")
            return

        # Genuine SMTP Mode
        self.log(f"Connecting to SMTP server {smtp_server}:{smtp_port}...")
        
        def send_email_thread():
            try:
                msg = MIMEText(body)
                msg['Subject'] = subject
                msg['From'] = sender_email
                msg['To'] = recipient

                server = smtplib.SMTP(smtp_server, smtp_port)
                server.starttls()
                server.login(sender_email, sender_password)
                server.sendmail(sender_email, [recipient], msg.as_string())
                server.quit()
                self.log("Email sent successfully via SMTP.")
                self.speak(f"The email has been successfully sent to {recipient}.")
            except Exception as e:
                self.log(f"SMTP Error: {e}")
                self.speak(f"Failed to send email. Please check your SMTP settings in config.json.")

        t = threading.Thread(target=send_email_thread, daemon=True)
        t.start()

    def fetch_wikipedia_summary(self, subject):
        """Fetches summary of a subject from Wikipedia API (keyless)."""
        self.log(f"Searching Wikipedia for '{subject}'...")
        try:
            # We query the Wikipedia API search endpoint to get the page title
            search_url = "https://en.wikipedia.org/w/api.php"
            search_params = {
                "action": "query",
                "list": "search",
                "srsearch": subject,
                "format": "json"
            }
            search_response = requests.get(search_url, params=search_params, timeout=5)
            if search_response.status_code == 200:
                search_data = search_response.json()
                results = search_data.get("query", {}).get("search", [])
                
                if results:
                    # Get the top search result title
                    best_title = results[0]["title"]
                    self.log(f"Found Wikipedia page: '{best_title}'")
                    
                    # Fetch page summary
                    summary_params = {
                        "action": "query",
                        "prop": "extracts",
                        "exintro": True,
                        "explaintext": True,
                        "titles": best_title,
                        "exchars": 400,  # limit to ~400 characters for concise speech
                        "format": "json"
                    }
                    summary_response = requests.get(search_url, params=summary_params, timeout=5)
                    if summary_response.status_code == 200:
                        pages = summary_response.json().get("query", {}).get("pages", {})
                        for page_id, page_data in pages.items():
                            extract = page_data.get("extract", "")
                            if extract:
                                # Truncate to first two sentences for spoken brevity if needed
                                sentences = extract.split(". ")
                                brief_extract = ". ".join(sentences[:2])
                                if not brief_extract.endswith("."):
                                    brief_extract += "."
                                self.speak(brief_extract)
                                return
                
                self.speak(f"I couldn't find a good description for '{subject}' on Wikipedia. Let me open a Google search for you.")
                webbrowser.open(f"https://www.google.com/search?q={subject}")
        except Exception as e:
            self.log(f"Wikipedia search error: {e}")
            self.speak("Sorry, I had trouble reaching Wikipedia. Let me perform a Google search instead.")
            webbrowser.open(f"https://www.google.com/search?q={subject}")

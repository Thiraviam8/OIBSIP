# J.A.R.V.I.S. Voice Assistant

A highly polished, modular Python-based Voice Assistant created for the **Oasis Infobyte Internship Program (OIBSIP) - Python Programming Track - Task 1**.

This assistant features both a **speech recognition microphone interface** and a **responsive dark-themed GUI**, allowing seamless fallback keyboard interaction when voice hardware or libraries (like PyAudio) are not configured.

---

## 🚀 Features

### 🌟 Beginner Tier (Fully Implemented)
- **Voice Capture**: Utilizes the `speech_recognition` module with automated background ambient noise calibration.
- **Friendly Greetings**: Responds to "Hello" and time-specific greets (Good Morning/Afternoon/Evening).
- **Time & Date Announcement**: Tells current local time and date on request.
- **Web Search**: Automatically opens Google Search in the default web browser when asked to search or google a query.
- **Error Handling**: Graceful feedback if audio cannot be transcribed or is unrecognized.
- **Text-to-Speech (TTS)**: Spoken audio feedback using the `pyttsx3` library for all assistant replies.

### 🔥 Advanced Tier (Fully Implemented)
- **Natural Language Parsing**: Simple, robust keyword intent parser that understands variation in user requests (e.g. "what time is it", "clock", "tell time").
- **Email Dispatch (SMTP)**: Sends email alerts via SMTP (`smtplib`). Falls back to a localized mock-email logging file (`mock_emails.txt`) if credentials are not configured, preventing runtime failure.
- **Audible Reminders**: Sets custom alarms/reminders with a background thread countdown that triggers system beeps (`winsound`) and spoken notifications when completed.
- **Weather Updates (Keyless Fallback)**: Retrieves live meteorological conditions from the `wttr.in` API (requiring no keys). Fulfills OWM API call requests if an API key is specified in the config.
- **General Knowledge Q&A**: Queries Wikipedia's search database for concise multi-sentence summaries of search subjects (with automatic browser fallback).
- **Customizable Command Set**: Supports loading user-defined voice cues from `config.json`, responding with custom strings or opening configured links.
- **Visual Interface**: Designed with a sleek cyberpunk dark mode palette, dynamic log terminal, status indicators, and an animated pulsating canvas representing the AI core.

---

## 🛠️ Setup Instructions

### Prerequisite: Install Python
Ensure Python (version 3.8 to 3.12 recommended) is installed on your Windows system.

### 1. Clone/Download the Code
Download and unzip this directory, ensuring the folder structure remains as:
```text
OIBSIP/Python-Task1-VoiceAssistant/
│
├── main.py
├── gui.py
├── assistant.py
├── config.json
├── requirements.txt
└── README.md
```

### 2. Install Dependencies
Open your command terminal in this directory and execute:
```bash
pip install -r requirements.txt
```

#### 💡 Audio Recording via SoundDevice:
To avoid the notorious Visual C++ compiler requirements when installing `pyaudio` on modern Python versions (like Python 3.14 on Windows), this project utilizes the **`sounddevice`** library. 

`sounddevice` contains precompiled PortAudio binaries, allowing you to install dependencies with simple pip commands and have voice recording functioning immediately!

---

## ⚙️ Configuration (`config.json`)

You can edit `config.json` inside your editor to customize the behavior of your assistant:
```json
{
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
    "who is your creator": "I was created as part of the Oasis Infobyte internship.",
    "open github": "https://github.com"
  }
}
```
Add new custom trigger-response pairs directly under the `custom_commands` block. If the value begins with `http` or `https`, the browser will automatically load the webpage.

---

## 🎙️ Command Examples
Try speaking or typing the following commands:
- **Greeting**: *"Hello"*, *"Hi Jarvis"*
- **Time/Date**: *"What time is it?"*, *"Tell me today's date"*
- **Google Search**: *"Search for machine learning tutorials"*, *"Google spaceships"*
- **Weather**: *"Weather in London"*, *"How is the weather of Paris?"*
- **Reminders**: *"Remind me to drink water in 10 seconds"*, *"Set a reminder for 5 minutes to stretch"*
- **General Knowledge**: *"What is photosynthesis?"*, *"Who is Albert Einstein?"*
- **Custom command**: *"Who is your creator?"*, *"Open GitHub"*

---

## 🔒 Privacy & Data Processing Disclosure
- **Local Audio Processing**: Speech is converted to text using Google's Web Speech API. None of your recordings are locally saved or logged.
- **External Web Requests**:
  - Weather queries are routed to either `wttr.in` or `api.openweathermap.org` containing only the city query.
  - General knowledge queries are forwarded to Wikipedia's open search endpoints.
  - Web searches are launched locally via default browsers.
- **Emails & Credentials**: All sensitive configurations (SMTP passwords, OWM API keys) reside exclusively on your local machine within `config.json`. We recommend using App Passwords if testing with Gmail.

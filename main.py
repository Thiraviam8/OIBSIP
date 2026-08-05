import os
import sys
import tkinter as tk

def check_dependencies():
    """Checks for required packages and prints friendly terminal output instructions if missing."""
    missing_packages = []
    
    # Check Speech Recognition
    try:
        import speech_recognition
    except ImportError:
        missing_packages.append("speechrecognition")
        
    # Check text to speech
    try:
        import pyttsx3
    except ImportError:
        missing_packages.append("pyttsx3")
        
    # Check network requests
    try:
        import requests
    except ImportError:
        missing_packages.append("requests")
        
    # Check pyaudio (microphone input)
    try:
        import pyaudio
    except ImportError:
        missing_packages.append("pyaudio")

    if missing_packages:
        print("="*60)
        print("WARNING: Some required Python packages are missing:")
        for pkg in missing_packages:
            print(f" - {pkg}")
        print("\nYou can install the required packages using pip:")
        print("  pip install -r requirements.txt")
        print("\nNote: If 'pyaudio' fails to install, try installing via:")
        print("  pip install pipwin")
        print("  pipwin install pyaudio")
        print("\nOr download precompiled PyAudio wheels from web matching your Python version.")
        print("The voice assistant will still launch, but microphone voice capture")
        print("will be disabled, allowing text-only command interaction.")
        print("="*60)
        print("\nAttempting to launch assistant anyway...\n")
        
if __name__ == "__main__":
    check_dependencies()
    
    # Import GUI inside __main__ to allow checking dependencies first
    try:
        from gui import AssistantGUI
    except ImportError as e:
        print(f"Failed to import GUI module: {e}")
        sys.exit(1)
        
    root = tk.Tk()
    app = AssistantGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.close)
    root.mainloop()

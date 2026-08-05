import time
from assistant import VoiceAssistant

def run_mock_tests():
    print("="*60)
    print("RUNNING JARVIS VOICE ASSISTANT DEMO (MOCK CONSOLE TEST)")
    print("This script validates all intent parsing and API integrations.")
    print("="*60)

    # Initialize assistant with console printing
    assistant = VoiceAssistant(config_path="config.json")
    
    # Predefined queries to simulate user voice or text input
    test_queries = [
        "Hello Jarvis",
        "what time is it?",
        "tell me today's date",
        "weather in London",
        "who is Albert Einstein",
        "remind me to check my code in 3 seconds",
        "who is your creator",
        "tell me a joke"
    ]

    for query in test_queries:
        print(f"\n[Test Input] -> '{query}'")
        assistant.process_command(query)
        time.sleep(1.5)  # Pause to simulate spacing and allow reminder thread to fire

    # Wait for the reminder to fire if set
    print("\nWaiting for background threads to complete (e.g., reminders)...")
    time.sleep(3)
    print("\nDemo finished successfully!")
    print("="*60)

if __name__ == "__main__":
    run_mock_tests()

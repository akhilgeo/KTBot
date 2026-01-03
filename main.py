import asyncio
import sys
from config import Config
from meeting_controller import MeetingController
from brain import Brain

async def main():
    print("--- AI KT Bot for Microsoft Teams ---")
    
    # 1. Topic or File Selection
    if len(sys.argv) > 1:
        user_input = " ".join(sys.argv[1:])
    else:
        user_input = input("Enter the KT Topic OR path to a PPTX/PDF file: ")
    
    if not user_input:
        print("Error: Input is required.")
        return

    import os
    file_path = None
    topic = user_input
    
    # Check if input is a file
    if os.path.isfile(user_input):
        file_path = user_input
        topic = os.path.basename(user_input)
        print(f"File detected: {file_path}")
    else:
        print(f"Topic detected: {topic}")

    duration_input = input("Enter duration for the KT session (in minutes): ")
    try:
        duration = int(duration_input)
    except ValueError:
        duration = 5 # Default
        print("Invalid duration. Defaulting to 5 minutes.")

    meeting_url = input("Enter Teams Meeting URL: ")
    if not meeting_url:
        print("Error: Meeting URL is required.")
        return

    print(f"\n[Configuration]")
    print(f"Topic: {topic}")
    print(f"Target: {meeting_url}")
    print(f"Bot Name: {Config.BOT_NAME}")
    print(f"\n[AUDIO CHECK]")
    print("Ensure your Windows Playback Device is set to 'CABLE Input' so Teams can hear the bot.")
    
    confirm = input("\nStart Session? (y/n): ")
    if confirm.lower() != 'y':
        print("Aborted.")
        return

    print("\nInitializing Bot...")
    brain = Brain(topic, duration, file_path)
    controller = MeetingController(brain)
    
    # Start the bot
    # We run the controller start in the main loop
    await controller.start(meeting_url)
    
    print("Bot finished.")

if __name__ == "__main__":
    asyncio.run(main())

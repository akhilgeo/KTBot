import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    TEAMS_EMAIL = os.getenv("TEAMS_EMAIL", "")
    TEAMS_PASSWORD = os.getenv("TEAMS_PASSWORD", "")
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    
    # Bot Settings
    BOT_NAME = "KT Bot"
    HEADLESS = False  # Must be False for Teams to work properly with media
    
    # Audio Settings
    TTS_ENGINE = "pyttsx3" # or 'openai'
    VOICE_ID = 0 # Index for pyttsx3 voice

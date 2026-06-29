import os
from dotenv import load_dotenv

# Load variables from a local .env file
load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

# Check if running in mock/simulation mode (if keys are missing or contain placeholders)
IS_MOCK_MODE = False
if (not GEMINI_API_KEY or 
    not YOUTUBE_API_KEY or 
    "your_actual" in GEMINI_API_KEY.lower() or 
    "YOUR_GEMINI" in GEMINI_API_KEY or 
    "example" in GEMINI_API_KEY or
    len(GEMINI_API_KEY.strip()) < 15):
    IS_MOCK_MODE = True

VERBOSE = os.getenv("VERBOSE", "True").lower() in ("true", "1", "yes")

def validate_config():
    """Validates configuration and prints mode status."""
    if not VERBOSE:
        return
    if IS_MOCK_MODE:
        print("\n==================================================")
        print(" [!] RUNNING IN SIMULATION/MOCK MODE")
        print("     The agent will simulate YouTube search,")
        print("     comments, and Gemini ReAct reasoning.")
        print("==================================================")
    else:
        print("\n==================================================")
        print(" [✓] RUNNING IN REAL API MODE")
        print("     Real Gemini and YouTube API calls enabled.")
        print("==================================================")

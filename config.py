import os
from dotenv import load_dotenv

load_dotenv()

# Plivo credentials
PLIVO_AUTH_ID = os.getenv("PLIVO_AUTH_ID")
PLIVO_AUTH_TOKEN = os.getenv("PLIVO_AUTH_TOKEN")

# GPT Realtime API
GPT_REALTIME_WS = os.getenv("GPT_REALTIME_WS")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# Public base URL (for serving audio to Plivo)
PUBLIC_BASE = os.getenv("PUBLIC_BASE", "https://your-public-host.example")

# Output directory for audio files
OUTPUT_DIR = os.path.join(os.getcwd(), "out_audio")
os.makedirs(OUTPUT_DIR, exist_ok=True)

import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file from backend directory
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
PORT = int(os.getenv("PORT", "8000"))
HOST = os.getenv("HOST", "127.0.0.1")

DEFAULT_TTS_VOICE = os.getenv("DEFAULT_TTS_VOICE", "en-US-ChristopherNeural")
WHISPER_MODEL = os.getenv("WHISPER_MODEL", "base")

# Storage Directories
DATA_DIR = BASE_DIR / os.getenv("DATA_DIR", "data")
UPLOADS_DIR = DATA_DIR / "uploads"
RENDERS_DIR = DATA_DIR / "renders"
AUDIO_DIR = DATA_DIR / "audio"
DB_PATH = DATA_DIR / "cinecut.db"

# Ensure directories exist
for folder in [DATA_DIR, UPLOADS_DIR, RENDERS_DIR, AUDIO_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

# Speaking rate calibration (words per minute)
WORDS_PER_MINUTE = 145

SUPPORTED_DURATIONS = [2, 5, 10, 15, 20, 30]

AVAILABLE_VOICES = [
    {"id": "en-US-ChristopherNeural", "name": "Christopher (US) - Authoritative / Documentary Male", "gender": "Male"},
    {"id": "en-US-AriaNeural", "name": "Aria (US) - Crisp / Engaging Female", "gender": "Female"},
    {"id": "en-US-GuyNeural", "name": "Guy (US) - Conversational Storyteller Male", "gender": "Male"},
    {"id": "en-US-JennyNeural", "name": "Jenny (US) - Warm / Dynamic Female", "gender": "Female"},
    {"id": "en-GB-RyanNeural", "name": "Ryan (UK) - Cinematic British Male", "gender": "Male"},
    {"id": "en-GB-SoniaNeural", "name": "Sonia (UK) - Narrative British Female", "gender": "Female"},
    {"id": "en-US-EricNeural", "name": "Eric (US) - Deep Dramatic Male", "gender": "Male"},
]

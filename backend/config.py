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
PREVIEWS_DIR = AUDIO_DIR / "previews"
DB_PATH = DATA_DIR / "cinecut.db"

# Ensure directories exist
for folder in [DATA_DIR, UPLOADS_DIR, RENDERS_DIR, AUDIO_DIR, PREVIEWS_DIR]:
    folder.mkdir(parents=True, exist_ok=True)

# Speaking rate calibration (words per minute)
WORDS_PER_MINUTE = 145

SUPPORTED_DURATIONS = [2, 5, 10, 15, 20, 30]

AVAILABLE_VOICES = [
    # --- Deep Movie Recap Narrators (English Male) ---
    {
        "id": "en-US-ChristopherNeural",
        "name": "Christopher (US) — Deep Authoritative Recapper",
        "gender": "Male",
        "language": "English (US)",
        "category": "Deep English Narrators",
        "description": "Signature deep, suspenseful movie recap voice popular on YouTube recap channels.",
        "sample_text": "Welcome back. Today we're diving into a mind-bending mystery where nothing is what it seems."
    },
    {
        "id": "en-US-EricNeural",
        "name": "Eric (US) — Deep Dramatic & Resonant",
        "gender": "Male",
        "language": "English (US)",
        "category": "Deep English Narrators",
        "description": "Deep baritone, brooding and intense. Ideal for psychological thrillers and horror recaps.",
        "sample_text": "As the shadows lengthen, the dark truth behind the experiment finally begins to unfold."
    },
    {
        "id": "en-US-GuyNeural",
        "name": "Guy (US) — Conversational & Suspenseful",
        "gender": "Male",
        "language": "English (US)",
        "category": "Deep English Narrators",
        "description": "Engaging, slightly casual yet suspenseful storytelling tone for fast-paced recaps.",
        "sample_text": "He didn't realize it yet, but that single decision had set off a chain reaction he couldn't stop."
    },
    {
        "id": "en-US-BrianNeural",
        "name": "Brian (US) — Mature & Gripping Storyteller",
        "gender": "Male",
        "language": "English (US)",
        "category": "Deep English Narrators",
        "description": "Mature, cinematic narrator with gravitas and excellent pacing.",
        "sample_text": "With time slipping through their fingers, every step forward led deeper into the trap."
    },
    {
        "id": "en-US-RogerNeural",
        "name": "Roger (US) — Classic Cinema Deep Baritone",
        "gender": "Male",
        "language": "English (US)",
        "category": "Deep English Narrators",
        "description": "Classic Hollywood documentary voice with rich low frequencies.",
        "sample_text": "Decades passed, but the legend of the lost vessel continued to haunt those who dared to search."
    },
    {
        "id": "en-US-AndrewNeural",
        "name": "Andrew (US) — Warm & Polished Storyteller",
        "gender": "Male",
        "language": "English (US)",
        "category": "Deep English Narrators",
        "description": "Crisp, warm documentary narration with strong emotional resonance.",
        "sample_text": "Across the wasteland, an unexpected discovery offered a glimmer of hope in a dying world."
    },
    {
        "id": "en-GB-RyanNeural",
        "name": "Ryan (UK) — Cinematic British Male",
        "gender": "Male",
        "language": "English (UK)",
        "category": "Deep English Narrators",
        "description": "Atmospheric British dramatic narrator for period, mystery, and sci-fi films.",
        "sample_text": "The quiet streets hid a conspiracy that would soon shake the empire to its very foundations."
    },
    {
        "id": "en-GB-ThomasNeural",
        "name": "Thomas (UK) — Deep Aristocratic Storyteller",
        "gender": "Male",
        "language": "English (UK)",
        "category": "Deep English Narrators",
        "description": "Distinguished, deep British voice suited for intricate psychological dramas.",
        "sample_text": "Some secrets are buried for a reason, but curiosity always demands a terrible price."
    },

    # --- Hindi Movie Explanation Narrators (हिंदी - Male & Female) ---
    {
        "id": "hi-IN-MadhurNeural",
        "name": "Madhur (हिंदी Male) — Deep Movie Explainer",
        "gender": "Male",
        "language": "Hindi (हिंदी)",
        "category": "Hindi Movie Explainers",
        "description": "Most popular Hindi movie recap narrator. Energetic, suspenseful, and gripping storytelling.",
        "sample_text": "यह कहानी शुरू होती है एक अनजान रहस्य से, जिसने पूरी दुनिया को हिला कर रख दिया।"
    },
    {
        "id": "hi-IN-SwaraNeural",
        "name": "Swara (हिंदी Female) — Expressive Hindi Storyteller",
        "gender": "Female",
        "language": "Hindi (हिंदी)",
        "category": "Hindi Movie Explainers",
        "description": "Clear, expressive and melodious Hindi narration with excellent dramatic timing.",
        "sample_text": "लेकिन जैसे ही उसने वो दरवाज़ा खोला, उसके सामने एक ऐसा सच आया जिसने सब कुछ बदल दिया।"
    },
    {
        "id": "en-IN-PrabhatNeural",
        "name": "Prabhat (Indian English Male) — Dramatic Explainer",
        "gender": "Male",
        "language": "Indian English",
        "category": "Hindi Movie Explainers",
        "description": "Deep Indian English accent with strong punchy cadence for suspenseful cinema recaps.",
        "sample_text": "At this point in the story, the stakes reach an all-time high, leaving our heroes no way out."
    },
    {
        "id": "en-IN-NeerjaExpressiveNeural",
        "name": "Neerja (Indian English Female) — Dynamic Narrator",
        "gender": "Female",
        "language": "Indian English",
        "category": "Hindi Movie Explainers",
        "description": "Modern, expressive Indian English female voice with natural story pacing.",
        "sample_text": "What seemed like a simple plan quickly spirals into an uncontrollable crisis."
    },
    {
        "id": "ur-PK-AsadNeural",
        "name": "Asad (Hindustani / Urdu Male) — Deep Intense Narrator",
        "gender": "Male",
        "language": "Hindustani / Urdu",
        "category": "Hindi Movie Explainers",
        "description": "Deep baritone Hindustani / Urdu male voice with rich dramatic impact.",
        "sample_text": "और फिर शुरू होता है एक ऐसा ख़तरनाक खेल, जहां हर क़दम पर मौत इंतज़ार कर रही थी।"
    },
    {
        "id": "ur-PK-UzmaNeural",
        "name": "Uzma (Hindustani / Urdu Female) — Narrative Voice",
        "gender": "Female",
        "language": "Hindustani / Urdu",
        "category": "Hindi Movie Explainers",
        "description": "Gentle, suspenseful and narrative female voice for emotional and dramatic recaps.",
        "sample_text": "कहानी के इस मोड़ पर पहुंचकर एक ऐसा राज़ सामने आता है, जिसकी किसी को उम्मीद नहीं थी।"
    },

    # --- Cinematic Female Narrators (English Female) ---
    {
        "id": "en-US-AriaNeural",
        "name": "Aria (US) — Crisp & Engaging Narrator",
        "gender": "Female",
        "language": "English (US)",
        "category": "Cinematic Female Narrators",
        "description": "Crisp, modern, and engaging female voice with superb clarity for video summaries.",
        "sample_text": "She immediately senses that something isn't right, but retreating now is not an option."
    },
    {
        "id": "en-US-JennyNeural",
        "name": "Jenny (US) — Dynamic & Emotional Storyteller",
        "gender": "Female",
        "language": "English (US)",
        "category": "Cinematic Female Narrators",
        "description": "Warm, emotional and versatile female storytelling voice.",
        "sample_text": "In that quiet moment, the full reality of what they had lost finally hit home."
    },
    {
        "id": "en-US-AvaNeural",
        "name": "Ava (US) — Contemporary & Natural Narrator",
        "gender": "Female",
        "language": "English (US)",
        "category": "Cinematic Female Narrators",
        "description": "Natural, conversational tone with great suspense building.",
        "sample_text": "Nobody could have predicted the revelation that was waiting just around the corner."
    },
    {
        "id": "en-US-EmmaNeural",
        "name": "Emma (US) — Subtle & Dramatic Voice",
        "gender": "Female",
        "language": "English (US)",
        "category": "Cinematic Female Narrators",
        "description": "Smooth, subtle pacing suited for noir, mystery, and character-driven recaps.",
        "sample_text": "Behind every closed door, another piece of the puzzle was waiting to be assembled."
    },
    {
        "id": "en-GB-SoniaNeural",
        "name": "Sonia (UK) — Sophisticated British Female",
        "gender": "Female",
        "language": "English (UK)",
        "category": "Cinematic Female Narrators",
        "description": "Elegant, articulate British female voice with cinematic flair.",
        "sample_text": "History has a way of repeating itself, especially when the truth is deliberately kept hidden."
    }
]

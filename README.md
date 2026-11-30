# CineCut AI — Automated Movie Summary & Video Recap Generator
### Autonomous Multimodal AI Ingestion, Nonlinear Editing (NLE) Automation & Neural Voiceover Assembly

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React%2018%20%2B%20TailwindCSS-61DAFB?logo=react&logoColor=black)](https://reactjs.org/)
[![FFmpeg](https://img.shields.io/badge/Video%20Engine-FFmpeg%20Local-007808?logo=ffmpeg&logoColor=white)](https://ffmpeg.org/)
[![Edge-TTS](https://img.shields.io/badge/Voiceover-Edge--TTS%20Neural-0078D4?logo=microsoft&logoColor=white)](https://github.com/rany2/edge-tts)
[![Gemini](https://img.shields.io/badge/Multimodal%20LLM-Google%20Gemini%202.5%20Flash-4285F4?logo=google&logoColor=white)](https://aistudio.google.com/)
[![License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

---

## 1. System Overview & Architecture Philosophy

**CineCut AI** is a production-grade automated Nonlinear Editing (NLE) and Multimodal AI Indexing workstation designed to ingest full-length movies (or title/plot synopses), detect visual cuts, extract/generate timestamped dialogue transcripts, synthesize an exhaustive **Master Recap Script (20–30 minutes, ~3,500 words)**, dynamically condense or expand it to calibrated target durations (**2 min, 5 min, 10 min, 15 min, 20 min, 30 min**), generate neural voiceover, and assemble a 1080p synchronized recap MP4 with audio ducking and stylized subtitles.

### Core Architectural Tenets
1. **Zero Recurring Software Costs:** Built entirely on open-source libraries (`FFmpeg`, `PySceneDetect`, `faster-whisper`, `edge-tts`, `FastAPI`, `SQLite`) and Google's free-tier Gemini API (`gemini-2.5-flash` via `google-genai`).
2. **Deterministic Millisecond Audio-Visual Sync:** Video subclips are extracted and dynamically adjusted to match neural voiceover chunks down to the millisecond using FFmpeg PTS speed-ramping and temporal padding.
3. **Dual Input Ingestion Modes:**
   - **Mode A (Full Movie Video):** Ingests `.mp4`, `.mkv`, `.mov`, `.avi` footage with optional `.srt` subtitles; extracts audio, generates timestamped dialogue index via `faster-whisper`, and indexes visual scene cuts with `PySceneDetect`.
   - **Mode B (Movie Title or Text Synopsis):** Generates structured narrative recap scripts and outputs an authentic 1080p video recap utilizing cinematic motion title/chapter cards with animated zoom/pan and burned subtitles.
4. **Editable Studio NLE Workflow:** Dark-mode studio timeline preview bar, interactive duration buttons, and full script editor allowing creators to review, tweak, and re-order beats prior to final rendering.

```
+----------------------------------------------------------------------------------------------------+
|                                    CINECUT AI PIPELINE ARCHITECTURE                                |
+----------------------------------------------------------------------------------------------------+
                                                  │
                 ┌────────────────────────────────┴────────────────────────────────┐
                 ▼                                                                 ▼
      [Mode A: Video Upload]                                            [Mode B: Title / Synopsis]
   (MP4/MKV/MOV + optional .srt)                                         (Movie Title + Plot Text)
                 │                                                                 │
   ┌─────────────┴─────────────┐                                                   │
   ▼                           ▼                                                   │
[FFmpeg Audio Extr.]    [PySceneDetect Cuts]                                       │
(16kHz mono WAV)        (ContentDetector 27.0)                                     │
   │                           │                                                   │
   ▼                           │                                                   │
[faster-whisper / SRT]         │                                                   │
(Timestamped Dialogue)         │                                                   │
   │                           │                                                   │
   └─────────────┬─────────────┘                                                   │
                 ▼                                                                 ▼
   [Scene & Timestamp Index]                                           [Synthetic Scene Index]
   (scene_id, start_tc, end_tc, dialogue, visual)                      (12 structured chapters)
                 │                                                                 │
                 └────────────────────────────────┬────────────────────────────────┘
                                                  ▼
                               [Stage 1: Master Script Engine]
                              (Gemini 2.5 Flash / Local Engine)
                         20-30 min comprehensive master recap script
                            ~3,500 words, 18-26 narrative beats
                                                  │
                                                  ▼
                          [Stage 2: Dynamic Duration Trimming]
                         (2m, 5m, 10m, 15m, 20m, 30m Duration Presets)
                        Calibrated @ 145 Words Per Minute (WPM)
                           Preserves 5-Act Dramatic Coherence
                                                  │
                                                  ▼
                                [Active Script Editor & Timeline]
                                (Manual review, re-order, tweak)
                                                  │
                 ┌────────────────────────────────┴────────────────────────────────┐
                 ▼                                                                 ▼
      [Neural Voiceover Engine]                                       [FFmpeg Assembly Pipeline]
     (edge-tts async synthesis)                                       (Subclip Extraction & Scaling)
      en-US-ChristopherNeural                                          1080p letterbox (1920x1080)
     ffprobe millisecond measure                                      PTS speed-ramp: (Da/Dv)*PTS
                 │                                                                 │
                 └────────────────────────────────┬────────────────────────────────┘
                                                  ▼
                                  [Audio-Visual Synchronization]
                                - Voiceover audio track (A1)
                                - Duck original movie audio to -28dB (A2)
                                - Burn stylized ASS yellow subtitles (V1)
                                                  │
                                                  ▼
                                     [FFmpeg Concat Demuxer]
                                     Seamless multi-segment stitch
                                                  │
                                                  ▼
                               [Final 1080p MP4 Download & Player]
```

---

## 2. Directory Structure

```
cinecut-ai/
├── backend/
│   ├── main.py                     # FastAPI application entrypoint & static mount
│   ├── config.py                   # Storage directories, voice catalog, constants
│   ├── database.py                 # SQLite schema initialization & connection helpers
│   ├── models.py                   # Database entities & query utilities
│   ├── schemas.py                  # Pydantic v2 validation models
│   ├── requirements.txt            # Python dependencies
│   ├── .env.example                # Configuration template
│   ├── .env                        # Local environment configuration
│   ├── test_pipeline.py            # Automated end-to-end integration test suite
│   ├── data/
│   │   ├── uploads/                # Source video and SRT files
│   │   ├── audio/                  # Synthesized neural MP3 segments
│   │   ├── renders/                # Segment subclips and final MP4 videos
│   │   └── cinecut.db              # SQLite relational job database
│   ├── services/
│   │   ├── __init__.py
│   │   ├── ingestion.py            # PySceneDetect, FFmpeg audio extraction, SRT parser
│   │   ├── script_engine.py        # Gemini 2.5 Flash Master Recap & 145 WPM Auto-Trimming
│   │   ├── voiceover.py            # Edge-TTS async synthesis & ffprobe duration measuring
│   │   └── video_assembly.py       # FFmpeg filtergraphs, speed ramping, audio ducking, ASS subs
│   └── routers/
│       ├── __init__.py
│       ├── projects.py             # Project CRUD, voice list, job polling
│       ├── media.py                # Media upload, PySceneDetect analysis trigger
│       ├── scripts.py              # Master script generation, duration trimming, beat editing
│       └── render.py               # Video assembly pipeline trigger & MP4 streaming download
├── frontend/
│   ├── package.json                # React 18, Vite, Tailwind CSS, Lucide icons
│   ├── vite.config.js              # Vite server & backend API proxy (/api, /static)
│   ├── tailwind.config.js          # Dark-mode Studio NLE color palette
│   ├── postcss.config.js
│   ├── index.html                  # HTML5 mount & typography links
│   └── src/
│       ├── main.jsx
│       ├── App.jsx                 # Studio controller & stage router
│       ├── index.css               # NLE scrollbars, clip gradients, glow utilities
│       ├── api/
│       │   └── client.js           # REST & job polling client
│       └── components/
│           ├── Header.jsx          # Workflow stepper & engine status badges
│           ├── IngestionWizard.jsx # Mode A/B input, drag-and-drop, analysis tracker
│           ├── TimelineBar.jsx     # Multi-track NLE visual clip ribbon with act color-coding
│           ├── DurationSelector.jsx# 2m, 5m, 10m, 15m, 20m, 30m auto-trim selectors
│           ├── ScriptEditor.jsx    # Narrative beat cards, timecode adjuster, live editor
│           ├── RenderDashboard.jsx # Real-time progress bar & execution log stream
│           └── VideoPreviewModal.jsx# 1080p HTML5 player, beat jumping, MP4 & script export
├── run_cinecut.py                  # Cross-platform unified Python launcher
├── setup_and_run.bat               # Windows one-click batch setup script
└── README.md                       # Complete technical architecture manual
```

---

## 3. Database Architecture (SQLite Schema)

All operational states, scenes, scripts, and background jobs are persisted in `backend/data/cinecut.db`:

### `projects` Table
| Column | Type | Description |
|---|---|---|
| `id` | TEXT (PK) | Unique project identifier (e.g., `4c8d2a1b`) |
| `title` | TEXT | Movie or series title |
| `mode` | TEXT | `'video'` (Mode A) or `'text'` (Mode B) |
| `source_video_path` | TEXT | Local absolute path to uploaded video |
| `source_srt_path` | TEXT | Local absolute path to uploaded SRT |
| `text_plot` | TEXT | Plot summary/synopsis for Mode B |
| `duration_seconds` | REAL | Total duration of source video |
| `target_duration_minutes` | INTEGER | Active duration target (2, 5, 10, 15, 20, 30) |
| `tts_voice` | TEXT | Selected edge-tts neural voice identifier |
| `burn_subtitles` | INTEGER | Boolean flag: 1 = burn ASS subtitles, 0 = no |
| `duck_movie_audio` | INTEGER | Boolean flag: 1 = duck ambient audio to -28dB, 0 = mute |
| `audio_duck_volume` | REAL | Ducking attenuation (default `0.04` = -28dB) |
| `final_video_path` | TEXT | Local path to rendered 1080p MP4 |
| `created_at` / `updated_at` | TEXT | ISO-8601 timestamps |

### `scenes` Table (Scene & Timestamp Index)
| Column | Type | Description |
|---|---|---|
| `id` | INTEGER (PK) | Autoincrement ID |
| `project_id` | TEXT (FK) | Reference to `projects.id` |
| `scene_idx` | INTEGER | Chronological scene sequence number |
| `start_tc` / `end_tc` | TEXT | Formatted timecodes (`HH:MM:SS.mmm`) |
| `start_sec` / `end_sec` | REAL | Exact seconds for FFmpeg slicing |
| `duration` | REAL | Scene cut duration in seconds |
| `dialogue` | TEXT | Extracted/transcribed dialogue lines in this interval |
| `visual_summary` | TEXT | Descriptive visual context for the shot |

---

## 4. Multi-Modal Ingestion Pipeline

### 1. Audio Extraction
FFmpeg extracts a clean 16kHz mono PCM WAV stream:
```bash
ffmpeg -y -i source_movie.mp4 -vn -acodec pcm_s16le -ar 16000 -ac 1 audio_16k.wav
```

### 2. Dialogue Subtitle Ingestion & STT
- **If `.srt` provided:** The file is parsed with Python's `srt` package into time-coded dialogue snippets.
- **If no `.srt` provided:** `faster-whisper` (base/tiny int8 model on CPU) transcribes speech segments with millisecond timestamps:
  ```python
  from faster_whisper import WhisperModel
  model = WhisperModel("base", device="cpu", compute_type="int8")
  segments, info = model.transcribe("audio_16k.wav", beam_size=3)
  ```

### 3. Scene Cut Detection
`PySceneDetect` ContentDetector scans the footage for shot boundaries:
```python
from scenedetect import detect, ContentDetector
scene_list = detect("source_movie.mp4", ContentDetector(threshold=27.0))
```
*Fallback:* If `PySceneDetect` or OpenCV is missing, the engine falls back to an adaptive temporal segmenter so ingestion never fails.

---

## 5. Two-Stage Master Script & Adaptive Duration Engine

### Stage 1: Master Script Generation
- Target: ~20-30 minutes (~3,500 words).
- Structured in 18 to 26 chronological narrative beats:
```json
[
  {
    "beat_idx": 1,
    "chapter": "Act I: Hook & World Introduction",
    "start_tc": "00:00:15",
    "end_tc": "00:01:45",
    "narration": "The story opens with an ominous silence...",
    "importance_score": 9,
    "visual_hint": "Establishing shot of protagonist arriving at facility"
  }
]
```

### Stage 2: Dynamic Duration Trimming Engine
Calibrated speaking rate is **145 Words Per Minute (WPM)**:
$$\text{Target Words} = \text{Target Minutes} \times 145$$

| Duration | Target Words | Typical Beat Count | Narrative Profile |
|---|---|---|---|
| **2 min** | ~290 words | 4–5 beats | Viral Teaser / Shorts Focus |
| **5 min** | ~725 words | 8–10 beats | Fast-Paced Overview |
| **10 min** | ~1,450 words | 14–16 beats | Standard YouTube Recap |
| **15 min** | ~2,175 words | 18–20 beats | Deep Narrative Breakdown |
| **20 min** | ~2,900 words | 20–22 beats | Extended Analysis |
| **30 min** | ~4,350 words | 24–26 beats | Complete Master Chronicle |

---

## 6. Voiceover & Audio-Visual Synchronization Pipeline

### 1. Neural Voiceover Synthesis (`edge-tts`) with Live Preview
Synthesizes speech asynchronously using Microsoft's free neural voice catalog across 3 specialized categories, with 1-click audio audition previews:

#### 🎬 Deep Movie Recap Narrators (English Male):
- `en-US-ChristopherNeural` — Christopher (US): Deep Authoritative Recapper (The classic Movie Recaps voice)
- `en-US-EricNeural` — Eric (US): Deep Dramatic & Resonant (Horror, psychological thrillers)
- `en-US-GuyNeural` — Guy (US): Conversational & Suspenseful Storyteller
- `en-US-BrianNeural` — Brian (US): Mature & Gripping Storyteller
- `en-US-RogerNeural` — Roger (US): Classic Hollywood Deep Baritone
- `en-US-AndrewNeural` — Andrew (US): Warm & Polished Documentary Voice
- `en-GB-RyanNeural` — Ryan (UK): Cinematic British Dramatic Voice
- `en-GB-ThomasNeural` — Thomas (UK): Deep Aristocratic British Storyteller

#### 🇮🇳 Hindi Movie Explanation Narrators (हिंदी - Male & Female):
- `hi-IN-MadhurNeural` — Madhur (हिंदी Male): Deep & Energetic Hindi Movie Explainer (जैसे Movie Fliks / Bollywood Explainers)
- `hi-IN-SwaraNeural` — Swara (हिंदी Female): Clear, Expressive & Melodic Hindi Storyteller
- `en-IN-PrabhatNeural` — Prabhat (Indian English Male): Deep Dramatic Indian Explainer
- `en-IN-NeerjaExpressiveNeural` — Neerja (Indian English Female): Dynamic & Engaging Indian Voice
- `ur-PK-AsadNeural` — Asad (Hindustani / Urdu Male): Intense & Deep Dramatic Voice
- `ur-PK-UzmaNeural` — Uzma (Hindustani / Urdu Female): Gentle & Descriptive Storyteller

#### 🎭 Cinematic Female Narrators (English Female):
- `en-US-AriaNeural` — Aria (US): Crisp, Confident & Engaging
- `en-US-JennyNeural` — Jenny (US): Dynamic & Emotional Female Storyteller
- `en-US-AvaNeural` — Ava (US): Contemporary & Natural Narrator
- `en-US-EmmaNeural` — Emma (US): Smooth, Subtle & Noir Dramatic Voice
- `en-GB-SoniaNeural` — Sonia (UK): Sophisticated British Female Narrator

> **Live Voice Audition:** Every voice features a 1-click **Preview** button in both the Ingestion Wizard and Render Dashboard (`GET /api/voices/{id}/preview`), caching high-fidelity 2–4s audio samples so creators can audition voices before final assembly.

Duration is measured via `ffprobe` down to the millisecond:
```python
dur = float(subprocess.check_output([
    "ffprobe", "-v", "error", "-show_entries", "format=duration",
    "-of", "default=noprint_wrappers=1:nokey=1", "beat_01.mp3"
]).decode().strip())
```

### 2. FFmpeg Speed-Ramping & Video Slicing
$$\text{Speed Ratio} = \frac{D_{audio}}{D_{video}}$$
Constrained between `0.75` and `1.35` to preserve natural motion:
```bash
setpts=RATIO*PTS,scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=30
```

### 3. Audio Ducking Filtergraph (-28dB Ambient Bed)
When `duck_movie_audio` is enabled:
```
[0:v] <speed_ramp_and_scale> [v];
[0:a] volume=0.04 [bg];
[1:a] volume=1.0 [vo];
[vo][bg] amix=inputs=2:duration=first:dropout_transition=2 [a]
```

### 4. Stylized YouTube Subtitles Burn-in
An ASS subtitle file is generated per segment with bold yellow text (`&H0000FFFF`), black outline (`&H00000000`, 3px), drop shadow, and lower-third placement. Burned into the video using FFmpeg's `subtitles` filter with DirectWrite font rendering.

### 5. Final Concat Demuxer
All standardized segments are stitched seamlessly using the FFmpeg concat demuxer:
```bash
ffmpeg -y -f concat -safe 0 -i concat_list.txt -c copy -movflags +faststart final_recap.mp4
```

---

## 7. Step-by-Step Installation & Local Setup Guide

### System Prerequisites
Ensure you have the following installed on your machine:
1. **Python 3.10+**: Download from [python.org](https://python.org).
2. **Node.js 18+ & npm**: Download from [nodejs.org](https://nodejs.org).
3. **FFmpeg & FFprobe**:
   - **Windows**: `winget install Gyan.FFmpeg` or `choco install ffmpeg`
   - **macOS**: `brew install ffmpeg`
   - **Ubuntu/Debian**: `sudo apt update && sudo apt install -y ffmpeg`

---

### Step 1: Clone the Repository
```bash
git clone https://github.com/NasirHussain03/CineCut-AI.git
cd CineCut-AI
```

---

### Step 2: Set Up Backend Environment

```bash
# Create and activate Python virtual environment
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
# source venv/bin/activate

# Install Python dependencies
pip install -r backend/requirements.txt
```

---

### Step 3: Configure Environment Variables

Copy `.env.example` to `.env`:
```bash
# On Windows:
copy backend\.env.example backend\.env

# On macOS/Linux:
# cp backend/.env.example backend/.env
```

Open `backend/.env` and paste your free Google Gemini API key:
```env
GOOGLE_API_KEY=your_gemini_api_key_here
PORT=8000
HOST=127.0.0.1
DEFAULT_TTS_VOICE=en-US-ChristopherNeural
WHISPER_MODEL=base
DATA_DIR=./data
```
> *(Note: You can get a free Gemini API Key from [aistudio.google.com](https://aistudio.google.com/). Even without an API key, CineCut AI runs out-of-the-box using its built-in local cinematic storytelling engine!)*

---

### Step 4: Install Frontend Dependencies

```bash
cd frontend
npm install
cd ..
```

---

### Step 5: Launch CineCut AI

#### Method A: One-Click Windows Batch Script
Double-click `setup_and_run.bat` or run:
```cmd
setup_and_run.bat
```

#### Method B: Unified Cross-Platform Python Runner
```bash
python run_cinecut.py
```

#### Method C: Manual Terminal Launch
- **Terminal 1 (Backend API):**
  ```bash
  cd backend
  python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
  ```
- **Terminal 2 (Frontend Studio UI):**
  ```bash
  cd frontend
  npm run dev
  ```

---

### Step 6: Access the Application

Open your browser:
- **CineCut Studio NLE Web Application:** [http://127.0.0.1:5173](http://127.0.0.1:5173) (or [http://127.0.0.1:8000](http://127.0.0.1:8000))
- **Interactive Swagger API Documentation:** [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

---

## 8. Git Push Instructions (Push to your GitHub)

If you have created a new repository on your GitHub account, push this project using:

```bash
# Verify remote repository URL
git remote -v
# If needed, set origin:
# git remote set-url origin https://github.com/NasirHussain03/CineCut-AI.git

# Push main branch to GitHub
git branch -M main
git push -u origin main
```

---

## 9. 🤖 One-Prompt Autonomous Setup for AI IDEs

> **Copy and paste the exact prompt below into Cursor, Windsurf, Google Antigravity, Claude Code, or GitHub Copilot. The AI agent will autonomously clone, install dependencies, configure environment files, verify the pipeline, and launch CineCut AI on your local computer with zero manual intervention:**

```markdown
Clone the CineCut AI repository from "https://github.com/NasirHussain03/CineCut-AI.git" into the current workspace.
Inspect the system environment to verify that ffmpeg and ffprobe are available in PATH (if missing on Windows, install via winget install Gyan.FFmpeg; on macOS via brew install ffmpeg; on Linux via apt install -y ffmpeg).
Create a Python virtual environment, activate it, and install all dependencies from backend/requirements.txt.
Copy backend/.env.example to backend/.env (optionally prompt or check for GOOGLE_API_KEY from Google AI Studio).
Navigate to frontend/, install npm dependencies using npm install, and run a production build test via npm run build.
Execute backend/test_pipeline.py to verify all multimodal ingestion, duration trimming, edge-tts neural voiceover, and FFmpeg 1080p video assembly endpoints.
Finally, launch the application using python run_cinecut.py and provide me with the live clickable local URL (http://127.0.0.1:5173).
```

---

## 10. License
Distributed under the MIT License. Built for autonomous video editors, content creators, and AI media engineers.

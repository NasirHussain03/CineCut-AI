import sqlite3
import json
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime
from config import DB_PATH

logger = logging.getLogger("cinecut.database")

def get_db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    # 1. Projects Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS projects (
        id TEXT PRIMARY KEY,
        title TEXT NOT NULL,
        mode TEXT NOT NULL DEFAULT 'video',
        source_video_path TEXT,
        source_srt_path TEXT,
        text_plot TEXT,
        duration_seconds REAL DEFAULT 0.0,
        target_duration_minutes INTEGER DEFAULT 10,
        tts_voice TEXT DEFAULT 'en-US-ChristopherNeural',
        burn_subtitles INTEGER DEFAULT 1,
        duck_movie_audio INTEGER DEFAULT 1,
        audio_duck_volume REAL DEFAULT 0.04,
        final_video_path TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )
    """)

    # 2. Scenes Index Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS scenes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id TEXT NOT NULL,
        scene_idx INTEGER NOT NULL,
        start_tc TEXT NOT NULL,
        end_tc TEXT NOT NULL,
        start_sec REAL NOT NULL,
        end_sec REAL NOT NULL,
        duration REAL NOT NULL,
        dialogue TEXT DEFAULT '',
        visual_summary TEXT DEFAULT '',
        FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE
    )
    """)

    # 3. Master Script Beats (Full ~20-30m comprehensive breakdown)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS master_beats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id TEXT NOT NULL,
        beat_idx INTEGER NOT NULL,
        chapter TEXT DEFAULT 'Act',
        narration TEXT NOT NULL,
        start_tc TEXT NOT NULL,
        end_tc TEXT NOT NULL,
        start_sec REAL NOT NULL,
        end_sec REAL NOT NULL,
        importance_score INTEGER DEFAULT 5,
        visual_hint TEXT DEFAULT '',
        FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE
    )
    """)

    # 4. Trimmed / Active Working Beats (Per Selected Duration)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS working_beats (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        project_id TEXT NOT NULL,
        duration_minutes INTEGER NOT NULL,
        beat_idx INTEGER NOT NULL,
        chapter TEXT DEFAULT 'Act',
        narration TEXT NOT NULL,
        start_tc TEXT NOT NULL,
        end_tc TEXT NOT NULL,
        start_sec REAL NOT NULL,
        end_sec REAL NOT NULL,
        audio_path TEXT DEFAULT '',
        audio_duration REAL DEFAULT 0.0,
        video_clip_path TEXT DEFAULT '',
        FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE
    )
    """)

    # 5. Background Jobs & Progress Tracking
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS jobs (
        id TEXT PRIMARY KEY,
        project_id TEXT NOT NULL,
        job_type TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'pending',
        progress REAL DEFAULT 0.0,
        stage TEXT DEFAULT '',
        message TEXT DEFAULT '',
        result_path TEXT DEFAULT '',
        error TEXT DEFAULT '',
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        FOREIGN KEY (project_id) REFERENCES projects (id) ON DELETE CASCADE
    )
    """)

    conn.commit()
    conn.close()
    logger.info("Database initialized successfully at %s", DB_PATH)

# Helper function to convert sqlite3.Row to dict
def row_to_dict(row: sqlite3.Row) -> Dict[str, Any]:
    return dict(row) if row else None

def rows_to_dicts(rows: List[sqlite3.Row]) -> List[Dict[str, Any]]:
    return [dict(r) for r in rows]

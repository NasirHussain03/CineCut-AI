import uuid
import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List, Dict, Any, Optional
from database import get_db, row_to_dict, rows_to_dicts
from schemas import MasterBeatItem, WorkingBeatItem, UpdateWorkingBeatsRequest, TrimScriptRequest
from services.script_engine import generate_master_recap_script, trim_master_script_to_duration
from config import WORDS_PER_MINUTE, GOOGLE_API_KEY

logger = logging.getLogger("cinecut.router.scripts")
router = APIRouter(prefix="/api/projects", tags=["Recap Scripts"])

@router.post("/{project_id}/generate-master-script")
def create_master_script(project_id: str):
    """
    Stage 1: Generate Master Recap Script (20-30 min target, ~3,500 words)
    Analyzes timestamped scenes and dialogue to produce comprehensive narrative beats.
    """
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
    proj = cursor.fetchone()
    if not proj:
        conn.close()
        raise HTTPException(status_code=404, detail="Project not found")

    cursor.execute("SELECT * FROM scenes WHERE project_id = ? ORDER BY scene_idx ASC", (project_id,))
    scenes = rows_to_dicts(cursor.fetchall())
    
    movie_title = proj["title"]
    mode = proj["mode"]
    text_plot = proj["text_plot"]
    total_dur = proj["duration_seconds"]

    logger.info("Generating Master Script for project '%s' (%s, %d scenes)...", movie_title, mode, len(scenes))
    master_beats = generate_master_recap_script(
        movie_title=movie_title,
        mode=mode,
        scenes=scenes,
        text_plot=text_plot,
        api_key=GOOGLE_API_KEY,
        total_duration_sec=total_dur
    )

    # Save to master_beats table
    cursor.execute("DELETE FROM master_beats WHERE project_id = ?", (project_id,))
    for b in master_beats:
        cursor.execute("""
        INSERT INTO master_beats (
            project_id, beat_idx, chapter, narration, start_tc, end_tc, start_sec, end_sec, importance_score, visual_hint
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            project_id, b["beat_idx"], b.get("chapter", "Act"), b["narration"],
            b["start_tc"], b["end_tc"], b["start_sec"], b["end_sec"],
            b.get("importance_score", 5), b.get("visual_hint", "")
        ))
    conn.commit()

    # Automatically initialize working beats with project's target duration (default 10 min)
    target_dur = proj["target_duration_minutes"] or 10
    trimmed = trim_master_script_to_duration(master_beats, target_dur, movie_title, GOOGLE_API_KEY)
    
    cursor.execute("DELETE FROM working_beats WHERE project_id = ?", (project_id,))
    for tb in trimmed:
        cursor.execute("""
        INSERT INTO working_beats (
            project_id, duration_minutes, beat_idx, chapter, narration, start_tc, end_tc, start_sec, end_sec
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            project_id, target_dur, tb["beat_idx"], tb.get("chapter", "Act"),
            tb["narration"], tb["start_tc"], tb["end_tc"], tb["start_sec"], tb["end_sec"]
        ))
    conn.commit()

    # Return refreshed master beats
    cursor.execute("SELECT * FROM master_beats WHERE project_id = ? ORDER BY beat_idx ASC", (project_id,))
    saved_master = rows_to_dicts(cursor.fetchall())
    conn.close()

    return {
        "message": f"Generated {len(saved_master)} master beats",
        "master_beats": saved_master,
        "default_duration": target_dur,
        "working_beats_count": len(trimmed)
    }

@router.get("/{project_id}/master-beats", response_model=List[MasterBeatItem])
def get_master_beats(project_id: str):
    """Fetch Master 20-30m Recap Script Beats"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM master_beats WHERE project_id = ? ORDER BY beat_idx ASC", (project_id,))
    rows = cursor.fetchall()
    conn.close()
    return rows_to_dicts(rows)

@router.post("/{project_id}/trim-script")
def trim_script(project_id: str, req: TrimScriptRequest):
    """
    Stage 2: Dynamic Duration Trimming Engine
    Select duration (2 min, 5 min, 10 min, 15 min, 20 min, 30 min)
    Condenses/expands Master Script to target duration at 145 WPM speaking rate.
    """
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
    proj = cursor.fetchone()
    if not proj:
        conn.close()
        raise HTTPException(status_code=404, detail="Project not found")

    cursor.execute("SELECT * FROM master_beats WHERE project_id = ? ORDER BY beat_idx ASC", (project_id,))
    master_beats = rows_to_dicts(cursor.fetchall())
    if not master_beats:
        conn.close()
        raise HTTPException(status_code=400, detail="Master script not generated yet. Generate master script first.")

    movie_title = proj["title"]
    duration_min = req.duration_minutes
    target_words = duration_min * WORDS_PER_MINUTE

    logger.info("Trimming script for project '%s' to %d minutes (~%d words)...", movie_title, duration_min, target_words)
    trimmed_beats = trim_master_script_to_duration(
        master_beats=master_beats,
        target_minutes=duration_min,
        movie_title=movie_title,
        api_key=GOOGLE_API_KEY
    )

    # Save to working_beats
    cursor.execute("DELETE FROM working_beats WHERE project_id = ?", (project_id,))
    for tb in trimmed_beats:
        cursor.execute("""
        INSERT INTO working_beats (
            project_id, duration_minutes, beat_idx, chapter, narration, start_tc, end_tc, start_sec, end_sec
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            project_id, duration_min, tb["beat_idx"], tb.get("chapter", "Act"),
            tb["narration"], tb["start_tc"], tb["end_tc"], tb["start_sec"], tb["end_sec"]
        ))
        
    cursor.execute("UPDATE projects SET target_duration_minutes = ? WHERE id = ?", (duration_min, project_id))
    conn.commit()

    cursor.execute("SELECT * FROM working_beats WHERE project_id = ? ORDER BY beat_idx ASC", (project_id,))
    saved_working = rows_to_dicts(cursor.fetchall())
    conn.close()

    total_words = sum(len(b["narration"].split()) for b in saved_working)
    return {
        "message": f"Trimmed script to {duration_min} minutes",
        "duration_minutes": duration_min,
        "target_words": target_words,
        "actual_words": total_words,
        "beats": saved_working
    }

@router.get("/{project_id}/working-beats", response_model=List[WorkingBeatItem])
def get_working_beats(project_id: str):
    """Get active working beats for video assembly"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM working_beats WHERE project_id = ? ORDER BY beat_idx ASC", (project_id,))
    rows = cursor.fetchall()
    conn.close()
    return rows_to_dicts(rows)

@router.put("/{project_id}/working-beats")
def update_working_beats(project_id: str, req: UpdateWorkingBeatsRequest):
    """Save manual user tweaks and edits to working beats before rendering"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM working_beats WHERE project_id = ?", (project_id,))
    for idx, b in enumerate(req.beats):
        cursor.execute("""
        INSERT INTO working_beats (
            project_id, duration_minutes, beat_idx, chapter, narration, start_tc, end_tc, start_sec, end_sec
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            project_id, b.duration_minutes, idx + 1, b.chapter,
            b.narration, b.start_tc, b.end_tc, b.start_sec, b.end_sec
        ))
    conn.commit()
    cursor.execute("SELECT * FROM working_beats WHERE project_id = ? ORDER BY beat_idx ASC", (project_id,))
    rows = rows_to_dicts(cursor.fetchall())
    conn.close()
    return {"message": "Working beats updated successfully", "beats": rows}

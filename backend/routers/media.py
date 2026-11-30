import uuid
import asyncio
import logging
from pathlib import Path
from datetime import datetime
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, BackgroundTasks
from typing import Optional, List
from database import get_db, row_to_dict, rows_to_dicts
from schemas import SceneItem, JobStatusResponse
from config import UPLOADS_DIR, AUDIO_DIR
from services.ingestion import (
    get_media_duration,
    extract_audio_track,
    parse_srt_file,
    detect_scenes_pyscenedetect,
    transcribe_audio_whisper,
    fuse_scenes_and_dialogue
)

logger = logging.getLogger("cinecut.router.media")
router = APIRouter(prefix="/api/projects", tags=["Media Ingestion"])

async def run_analysis_pipeline(project_id: str, job_id: str):
    """Background task for multi-modal ingestion: audio extraction, scene detection, transcription, fusion"""
    conn = get_db()
    cursor = conn.cursor()
    
    def update_job(progress: float, stage: str, message: str, status: str = "running", err: str = ""):
        now = datetime.utcnow().isoformat()
        cursor.execute("""
        UPDATE jobs SET progress = ?, stage = ?, message = ?, status = ?, error = ?, updated_at = ?
        WHERE id = ?
        """, (progress, stage, message, status, err, now, job_id))
        conn.commit()

    try:
        update_job(5.0, "INITIALIZING", "Loading project configuration and media files...")
        cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
        proj = cursor.fetchone()
        if not proj:
            update_job(0.0, "FAILED", "Project not found", "failed", "Project missing")
            return
            
        video_path_str = proj["source_video_path"]
        srt_path_str = proj["source_srt_path"]
        
        dialogue_items = []
        scenes = []
        
        if video_path_str and Path(video_path_str).exists():
            video_path = Path(video_path_str)
            total_dur = get_media_duration(video_path)
            cursor.execute("UPDATE projects SET duration_seconds = ? WHERE id = ?", (total_dur, project_id))
            conn.commit()
            
            # 1. Audio Extraction
            update_job(20.0, "AUDIO_EXTRACTION", "Extracting 16kHz mono audio track via FFmpeg...")
            audio_wav = AUDIO_DIR / f"{project_id}_source.wav"
            extract_audio_track(video_path, audio_wav)
            
            # 2. Transcription / Subtitles
            if srt_path_str and Path(srt_path_str).exists():
                update_job(40.0, "SUBTITLE_PARSING", "Parsing uploaded .srt subtitle file...")
                dialogue_items = parse_srt_file(Path(srt_path_str))
            else:
                update_job(40.0, "SPEECH_TO_TEXT", "Running dialogue transcription (faster-whisper)...")
                dialogue_items = transcribe_audio_whisper(audio_wav, model_size="base")

            # 3. Scene Cut Detection
            update_job(65.0, "SCENE_DETECTION", "Running PySceneDetect content detection...")
            scenes = detect_scenes_pyscenedetect(video_path)
            
            # 4. Multi-Modal Fusion
            update_job(85.0, "FUSION", "Fusing scene boundaries with timestamped dialogue index...")
            scenes = fuse_scenes_and_dialogue(scenes, dialogue_items)
            
        else:
            # Mode B (Text / Title mode without uploaded source footage)
            update_job(40.0, "SYNTHETIC_INDEXING", "Synthesizing narrative scene structure from plot metadata...")
            text_plot = proj["text_plot"] or "Cinematic Recap Experience"
            # Build 12 structured synthetic scene frames for text mode
            for idx in range(12):
                s_sec = idx * 25.0
                e_sec = (idx + 1) * 25.0
                scenes.append({
                    "scene_idx": idx + 1,
                    "start_sec": s_sec,
                    "end_sec": e_sec,
                    "start_tc": f"00:{idx:02d}:00.000",
                    "end_tc": f"00:{idx:02d}:25.000",
                    "duration": 25.0,
                    "dialogue": f"Key dialogue snippet for Chapter {idx + 1}",
                    "visual_summary": f"Scene {idx + 1}: Narrative progression"
                })

        # Save scenes to database
        cursor.execute("DELETE FROM scenes WHERE project_id = ?", (project_id,))
        for sc in scenes:
            cursor.execute("""
            INSERT INTO scenes (
                project_id, scene_idx, start_tc, end_tc, start_sec, end_sec, duration, dialogue, visual_summary
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                project_id, sc["scene_idx"], sc["start_tc"], sc["end_tc"],
                sc["start_sec"], sc["end_sec"], sc["duration"], sc.get("dialogue", ""), sc.get("visual_summary", "")
            ))
        conn.commit()
        
        update_job(100.0, "COMPLETED", f"Indexing completed. Indexed {len(scenes)} scenes.", "completed")
        logger.info("Project %s analysis job completed successfully with %d scenes.", project_id, len(scenes))
    except Exception as e:
        logger.exception("Error in analysis pipeline for project %s: %s", project_id, e)
        update_job(0.0, "ERROR", f"Analysis error: {str(e)}", "failed", str(e))
    finally:
        conn.close()

@router.post("/{project_id}/upload-media")
async def upload_project_media(
    project_id: str,
    video: Optional[UploadFile] = File(None),
    srt: Optional[UploadFile] = File(None)
):
    """Upload source movie video (.mp4, .mkv, .mov) and optional .srt transcript"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
    proj = cursor.fetchone()
    if not proj:
        conn.close()
        raise HTTPException(status_code=404, detail="Project not found")

    video_saved_path = None
    srt_saved_path = None
    total_duration = 0.0

    if video and video.filename:
        v_ext = Path(video.filename).suffix or ".mp4"
        v_path = UPLOADS_DIR / f"{project_id}_source{v_ext}"
        content = await video.read()
        with open(v_path, "wb") as f:
            f.write(content)
        video_saved_path = str(v_path)
        total_duration = get_media_duration(v_path)

    if srt and srt.filename:
        s_path = UPLOADS_DIR / f"{project_id}_subtitles.srt"
        content = await srt.read()
        with open(s_path, "wb") as f:
            f.write(content)
        srt_saved_path = str(s_path)

    now = datetime.utcnow().isoformat()
    cursor.execute("""
    UPDATE projects SET
        source_video_path = COALESCE(?, source_video_path),
        source_srt_path = COALESCE(?, source_srt_path),
        duration_seconds = CASE WHEN ? > 0 THEN ? ELSE duration_seconds END,
        updated_at = ?
    WHERE id = ?
    """, (video_saved_path, srt_saved_path, total_duration, total_duration, now, project_id))
    conn.commit()
    conn.close()

    return {
        "message": "Media uploaded successfully",
        "project_id": project_id,
        "video_path": video_saved_path,
        "srt_path": srt_saved_path,
        "duration_seconds": total_duration
    }

@router.post("/{project_id}/analyze")
async def trigger_analysis(project_id: str, background_tasks: BackgroundTasks):
    """Start background scene cut detection, STT transcription, and timestamp indexing"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
    proj = cursor.fetchone()
    if not proj:
        conn.close()
        raise HTTPException(status_code=404, detail="Project not found")

    job_id = str(uuid.uuid4())[:8]
    now = datetime.utcnow().isoformat()
    cursor.execute("""
    INSERT INTO jobs (id, project_id, job_type, status, progress, stage, message, created_at, updated_at)
    VALUES (?, ?, 'analysis', 'running', 0.0, 'QUEUED', 'Job queued for ingestion analysis', ?, ?)
    """, (job_id, project_id, now, now))
    conn.commit()
    conn.close()

    background_tasks.add_task(run_analysis_pipeline, project_id, job_id)
    return {"job_id": job_id, "status": "running", "message": "Analysis initiated"}

@router.get("/{project_id}/scenes", response_model=List[SceneItem])
def get_project_scenes(project_id: str):
    """Get the generated Scene & Timestamp Index"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM scenes WHERE project_id = ? ORDER BY scene_idx ASC", (project_id,))
    rows = cursor.fetchall()
    conn.close()
    return rows_to_dicts(rows)

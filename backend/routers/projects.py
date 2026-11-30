import uuid
import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict, Any
from database import get_db, row_to_dict, rows_to_dicts
from schemas import ProjectCreateRequest, ProjectResponse, JobStatusResponse, VoiceInfo
from config import AVAILABLE_VOICES, UPLOADS_DIR, RENDERS_DIR, AUDIO_DIR

logger = logging.getLogger("cinecut.router.projects")
router = APIRouter(prefix="/api", tags=["Projects"])

@router.get("/voices", response_model=List[VoiceInfo])
def list_voices():
    """List available neural TTS voices"""
    return AVAILABLE_VOICES

@router.get("/projects", response_model=List[ProjectResponse])
def list_projects():
    """List all recap projects"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM projects ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows_to_dicts(rows)

@router.post("/projects", response_model=ProjectResponse)
def create_project(req: ProjectCreateRequest):
    """Create a new CineCut AI project"""
    project_id = str(uuid.uuid4())[:8]
    now_str = datetime.utcnow().isoformat()
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO projects (
        id, title, mode, text_plot, target_duration_minutes,
        tts_voice, burn_subtitles, duck_movie_audio, created_at, updated_at
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        project_id, req.title, req.mode, req.text_plot, req.target_duration_minutes,
        req.tts_voice, int(req.burn_subtitles), int(req.duck_movie_audio), now_str, now_str
    ))
    conn.commit()
    
    cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
    row = cursor.fetchone()
    conn.close()
    return row_to_dict(row)

@router.get("/projects/{project_id}", response_model=ProjectResponse)
def get_project(project_id: str):
    """Get project by ID"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Project not found")
    return row_to_dict(row)

@router.delete("/projects/{project_id}")
def delete_project(project_id: str):
    """Delete project and associated database rows"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM projects WHERE id = ?", (project_id,))
    cursor.execute("DELETE FROM scenes WHERE project_id = ?", (project_id,))
    cursor.execute("DELETE FROM master_beats WHERE project_id = ?", (project_id,))
    cursor.execute("DELETE FROM working_beats WHERE project_id = ?", (project_id,))
    cursor.execute("DELETE FROM jobs WHERE project_id = ?", (project_id,))
    conn.commit()
    conn.close()
    return {"message": "Project deleted successfully", "id": project_id}

@router.get("/jobs/{job_id}", response_model=JobStatusResponse)
def get_job_status(job_id: str):
    """Query progress and status of background task"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM jobs WHERE id = ?", (job_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Job not found")
    return row_to_dict(row)

import uuid
import logging
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import FileResponse
from typing import List, Dict, Any
from database import get_db, row_to_dict, rows_to_dicts
from schemas import ProjectCreateRequest, ProjectResponse, JobStatusResponse, VoiceInfo
from config import AVAILABLE_VOICES, UPLOADS_DIR, RENDERS_DIR, AUDIO_DIR
from services.voiceover import get_or_create_voice_preview

logger = logging.getLogger("cinecut.router.projects")
router = APIRouter(prefix="/api", tags=["Projects"])

@router.get("/voices", response_model=List[VoiceInfo])
def list_voices():
    """List available neural TTS voices enriched with preview links"""
    enriched = []
    for v in AVAILABLE_VOICES:
        item = dict(v)
        item["preview_url"] = f"/api/voices/{v['id']}/preview"
        enriched.append(item)
    return enriched

@router.get("/voices/{voice_id}/preview")
async def get_voice_preview(voice_id: str):
    """Serve or generate a short 2-4s audio preview for the requested neural voice"""
    matched = next((v for v in AVAILABLE_VOICES if v["id"] == voice_id), None)
    if not matched:
        raise HTTPException(status_code=404, detail="Voice ID not recognized")
        
    try:
        preview_path = await get_or_create_voice_preview(voice_id)
        if not preview_path.exists():
            raise HTTPException(status_code=500, detail="Failed to synthesize voice preview")
        return FileResponse(
            path=preview_path,
            media_type="audio/mpeg",
            filename=f"preview_{voice_id}.mp3"
        )
    except Exception as e:
        logger.exception("Error serving voice preview for %s: %s", voice_id, e)
        raise HTTPException(status_code=500, detail=str(e))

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

import uuid
import asyncio
import logging
from pathlib import Path
from datetime import datetime
from fastapi import APIRouter, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
from typing import Optional
from database import get_db, row_to_dict, rows_to_dicts
from schemas import RenderRequest, JobStatusResponse
from config import RENDERS_DIR, AUDIO_DIR
from services.voiceover import synthesize_all_beats
from services.video_assembly import (
    render_synced_video_subclip,
    render_mode_b_motion_card,
    concatenate_segments
)

logger = logging.getLogger("cinecut.router.render")
router = APIRouter(prefix="/api/projects", tags=["Video Assembly & Export"])

async def run_render_pipeline(project_id: str, job_id: str, render_req: RenderRequest):
    """
    Background worker:
    1. Synthesize neural voiceovers via edge-tts
    2. Measure millisecond audio durations
    3. Generate/slice synchronized video segments
    4. Duck/mute movie audio & burn subtitles
    5. Concatenate into pristine final 1080p MP4
    """
    conn = get_db()
    cursor = conn.cursor()

    def update_job(progress: float, stage: str, message: str, status: str = "running", result: str = "", err: str = ""):
        now = datetime.utcnow().isoformat()
        cursor.execute("""
        UPDATE jobs SET progress = ?, stage = ?, message = ?, status = ?, result_path = ?, error = ?, updated_at = ?
        WHERE id = ?
        """, (progress, stage, message, status, result, err, now, job_id))
        conn.commit()

    try:
        update_job(5.0, "INITIALIZING", "Loading project beats and media configuration...")
        cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
        proj = cursor.fetchone()
        if not proj:
            update_job(0.0, "FAILED", "Project not found", "failed", "", "Project missing")
            return

        cursor.execute("SELECT * FROM working_beats WHERE project_id = ? ORDER BY beat_idx ASC", (project_id,))
        beats = rows_to_dicts(cursor.fetchall())
        if not beats:
            update_job(0.0, "FAILED", "No working beats found to render", "failed", "", "Empty beats")
            return

        total_beats = len(beats)
        voice = render_req.tts_voice or proj["tts_voice"] or "en-US-ChristopherNeural"
        burn_subtitles = render_req.burn_subtitles if render_req.burn_subtitles is not None else bool(proj["burn_subtitles"])
        duck_audio = render_req.duck_movie_audio if render_req.duck_movie_audio is not None else bool(proj["duck_movie_audio"])
        audio_duck_vol = proj["audio_duck_volume"] or 0.04
        mode = proj["mode"]
        video_path_str = proj["source_video_path"]
        movie_title = proj["title"]

        # Step 1: Synthesize Voiceover Audio
        update_job(15.0, "VOICEOVER_SYNTHESIS", f"Synthesizing neural voiceover ({voice}) for {total_beats} beats...")
        
        async def progress_hook(pct, msg):
            scaled = 15.0 + (pct * 0.35) # 15% -> 50%
            update_job(scaled, "VOICEOVER_SYNTHESIS", msg)

        synthesized_beats = await synthesize_all_beats(beats, project_id, voice=voice, progress_callback=progress_hook)

        # Update audio paths & durations in DB
        for b in synthesized_beats:
            cursor.execute("""
            UPDATE working_beats SET audio_path = ?, audio_duration = ? WHERE id = ?
            """, (b["audio_path"], b["audio_duration"], b["id"]))
        conn.commit()

        # Step 2: Video Segment Extraction & Synchronization
        update_job(50.0, "VIDEO_ASSEMBLY", "Rendering video segments with millisecond audio-visual sync...")
        segment_files = []
        is_mode_a = (mode == "video" and video_path_str and Path(video_path_str).exists())

        for idx, beat in enumerate(synthesized_beats):
            beat_idx = beat["beat_idx"]
            audio_p = Path(beat["audio_path"])
            audio_dur = beat["audio_duration"]
            seg_out = RENDERS_DIR / f"{project_id}_seg_{beat_idx:03d}.mp4"
            
            sub_pct = 50.0 + ((idx / total_beats) * 40.0) # 50% -> 90%
            update_job(sub_pct, "VIDEO_ASSEMBLY", f"Assembling segment {idx + 1}/{total_beats} ({beat.get('chapter', 'Act')})...")

            if is_mode_a:
                success = render_synced_video_subclip(
                    source_video_path=Path(video_path_str),
                    audio_path=audio_p,
                    start_sec=beat["start_sec"],
                    end_sec=beat["end_sec"],
                    audio_duration=audio_dur,
                    output_segment_path=seg_out,
                    burn_subtitles=burn_subtitles,
                    duck_movie_audio=duck_audio,
                    audio_duck_volume=audio_duck_vol,
                    narration=beat["narration"],
                    chapter=beat.get("chapter", ""),
                    beat_idx=beat_idx
                )
            else:
                success = render_mode_b_motion_card(
                    movie_title=movie_title,
                    chapter=beat.get("chapter", f"Act {beat_idx}"),
                    narration=beat["narration"],
                    duration=audio_dur,
                    output_segment_path=seg_out,
                    audio_path=audio_p,
                    beat_idx=beat_idx
                )

            if success and seg_out.exists():
                segment_files.append(seg_out)
                cursor.execute("UPDATE working_beats SET video_clip_path = ? WHERE id = ?", (str(seg_out), beat["id"]))
                conn.commit()
            else:
                logger.error("Failed to assemble segment %d", beat_idx)

        if not segment_files:
            update_job(0.0, "FAILED", "Failed to render video segments", "failed", "", "Render failed")
            return

        # Step 3: Seamless Final Concatenation
        update_job(92.0, "CONCATENATION", f"Stitching {len(segment_files)} segments into final 1080p MP4...")
        timestamp_str = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        final_mp4 = RENDERS_DIR / f"{project_id}_recap_{timestamp_str}.mp4"
        
        concat_ok = concatenate_segments(segment_files, final_mp4)
        if not concat_ok or not final_mp4.exists():
            update_job(0.0, "FAILED", "Concatenation failed", "failed", "", "Concat failed")
            return

        cursor.execute("UPDATE projects SET final_video_path = ? WHERE id = ?", (str(final_mp4), project_id))
        conn.commit()

        rel_result_url = f"/api/projects/{project_id}/download"
        update_job(100.0, "COMPLETED", "Final 1080p recap video rendered successfully!", "completed", rel_result_url)
        logger.info("Project %s render completed successfully: %s", project_id, final_mp4)
    except Exception as e:
        logger.exception("Error in render pipeline for project %s: %s", project_id, e)
        update_job(0.0, "ERROR", f"Render pipeline error: {str(e)}", "failed", "", str(e))
    finally:
        conn.close()

@router.post("/{project_id}/render")
def trigger_render(project_id: str, req: RenderRequest, background_tasks: BackgroundTasks):
    """
    Trigger full voiceover synthesis and FFmpeg video assembly
    """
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
    VALUES (?, ?, 'render', 'running', 0.0, 'QUEUED', 'Render job queued for execution', ?, ?)
    """, (job_id, project_id, now, now))
    conn.commit()
    conn.close()

    background_tasks.add_task(run_render_pipeline, project_id, job_id, req)
    return {"job_id": job_id, "status": "running", "message": "Render job dispatched"}

@router.get("/{project_id}/download")
def download_recap_video(project_id: str):
    """Serve final rendered MP4 for streaming preview or direct download"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
    proj = cursor.fetchone()
    conn.close()

    if not proj or not proj["final_video_path"]:
        raise HTTPException(status_code=404, detail="Rendered video not found. Render project first.")

    video_path = Path(proj["final_video_path"])
    if not video_path.exists():
        raise HTTPException(status_code=404, detail="Video file does not exist on disk.")

    safe_title = "".join(c for c in proj["title"] if c.isalnum() or c in (' ', '_', '-')).strip()
    download_filename = f"{safe_title}_Recap_CineCut.mp4"

    return FileResponse(
        path=video_path,
        media_type="video/mp4",
        filename=download_filename
    )

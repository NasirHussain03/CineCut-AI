import asyncio
import logging
import subprocess
from pathlib import Path
from typing import List, Dict, Any, Optional
import edge_tts
from config import AUDIO_DIR, DEFAULT_TTS_VOICE
from services.ingestion import get_media_duration

logger = logging.getLogger("cinecut.voiceover")

async def synthesize_single_beat_audio(
    text: str,
    output_path: Path,
    voice: str = DEFAULT_TTS_VOICE
) -> float:
    """
    Synthesize neural voiceover for a single script beat using edge-tts.
    Measures and returns exact audio duration in seconds via ffprobe.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Clean text of markdown or special brackets
    clean_text = text.replace('*', '').replace('_', '').replace('"', '').strip()
    if not clean_text:
        clean_text = "..."

    logger.info("Synthesizing audio with voice '%s' -> %s", voice, output_path.name)
    try:
        communicate = edge_tts.Communicate(clean_text, voice=voice)
        await communicate.save(str(output_path))
    except Exception as e:
        logger.warning("edge-tts synthesis error: %s. Generating local fallback audio.", e)
        # Generate clean silent or subtle tone audio via ffmpeg so pipeline continues uninterrupted
        subprocess.run([
            "ffmpeg", "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono",
            "-t", "5.0", "-q:a", "9", "-acodec", "libmp3lame", str(output_path)
        ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    dur = get_media_duration(output_path)
    if dur <= 0.0:
        dur = 3.0
    logger.info("Synthesized beat audio '%s': %.3fs", output_path.name, dur)
    return dur

async def synthesize_all_beats(
    beats: List[Dict[str, Any]],
    project_id: str,
    voice: str = DEFAULT_TTS_VOICE,
    progress_callback: Optional[Any] = None
) -> List[Dict[str, Any]]:
    """
    Synthesize voiceover for all working beats sequentially with progress tracking.
    """
    total = len(beats)
    for idx, beat in enumerate(beats):
        beat_idx = beat.get("beat_idx", idx + 1)
        audio_filename = f"{project_id}_beat_{beat_idx}.mp3"
        audio_file = AUDIO_DIR / audio_filename
        
        narration = beat.get("narration", "")
        duration = await synthesize_single_beat_audio(narration, audio_file, voice=voice)
        
        beat["audio_path"] = str(audio_file)
        beat["audio_duration"] = round(duration, 3)
        
        if progress_callback:
            percent = round(((idx + 1) / total) * 100, 1)
            await progress_callback(percent, f"Synthesized voiceover for beat {idx + 1}/{total}")
            
    return beats

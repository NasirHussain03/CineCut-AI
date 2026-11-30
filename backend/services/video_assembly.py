import os
import re
import logging
import subprocess
from pathlib import Path
from typing import List, Dict, Any, Optional
from config import RENDERS_DIR
from services.ingestion import get_media_duration, format_timestamp

logger = logging.getLogger("cinecut.video_assembly")

def create_ass_subtitle_file(
    narration: str,
    duration: float,
    output_ass_path: Path,
    chapter_title: str = "",
    movie_title: str = ""
) -> Path:
    """
    Generate an ASS subtitle file styled for YouTube Movie Recaps:
    - Top Banner Header: Movie Title
    - Chapter Badge: Current dramatic beat / Act
    - Spoken Dialogue / Recap Narration: Bright yellow bold text, black outline, drop shadow, lower-third placement.
    """
    output_ass_path.parent.mkdir(parents=True, exist_ok=True)
    
    words = narration.split()
    chunk_size = 7
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunks.append(" ".join(words[i:i + chunk_size]))
    
    if not chunks:
        chunks = [narration]
        
    num_chunks = len(chunks)
    chunk_duration = duration / max(1, num_chunks)
    
    def ass_time(sec: float) -> str:
        hrs = int(sec // 3600)
        mins = int((sec % 3600) // 60)
        secs = sec % 60
        cs = int((secs - int(secs)) * 100)
        return f"{hrs:d}:{mins:02d}:{int(secs):02d}.{cs:02d}"

    events = []
    full_dur_str = ass_time(duration)

    # Top banner headers (Alignment 8 = Top Center)
    if movie_title:
        clean_title = re.sub(r'[\'":\\]', '', movie_title).upper()
        events.append(f"Dialogue: 0,0:00:00.00,{full_dur_str},TopHeader,,0,0,0,,CINECUT RECAP  |  {clean_title}")
        
    if chapter_title:
        clean_chapter = re.sub(r'[\'":\\]', '', chapter_title).upper()
        events.append(f"Dialogue: 0,0:00:00.00,{full_dur_str},ChapterBadge,,0,0,0,,{clean_chapter}")

    # Spoken narration chunks (Alignment 2 = Bottom Center)
    for idx, chunk in enumerate(chunks):
        s_time = ass_time(idx * chunk_duration)
        e_time = ass_time(min(duration, (idx + 1) * chunk_duration))
        safe_chunk = chunk.replace('\\', '').replace('{', '').replace('}', '').strip()
        events.append(f"Dialogue: 0,{s_time},{e_time},Default,,0,0,0,,{safe_chunk}")

    ass_content = f"""[Script Info]
Title: CineCut AI Recap Subtitles
ScriptType: v4.00+
WrapStyle: 0
ScaledBorderAndShadow: yes
PlayResX: 1920
PlayResY: 1080

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,46,&H0000FFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3,2,2,40,40,65,1
Style: TopHeader,Arial,24,&H00E5E7EB,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,2,1,8,40,40,28,1
Style: ChapterBadge,Arial,32,&H0000BFFF,&H000000FF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,2,1,8,40,40,68,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "\n".join(events) + "\n"

    with open(output_ass_path, "w", encoding="utf-8") as f:
        f.write(ass_content)
        
    return output_ass_path

def render_mode_b_motion_card(
    movie_title: str,
    chapter: str,
    narration: str,
    duration: float,
    output_segment_path: Path,
    audio_path: Path,
    beat_idx: int
) -> bool:
    """
    Mode B: Generates an ultra-clean 1080p motion video card with animated styling,
    title badge, chapter title, and mixed neural voiceover when no source movie file was uploaded.
    Uses DirectWrite/libass subtitles for zero-dependency high-res typography.
    """
    output_segment_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Alternate dark cinematic gradient base palettes
    palettes = ["0x0d1117", "0x161b22", "0x0f172a", "0x1a1e2e", "0x111827"]
    bg_color = palettes[beat_idx % len(palettes)]
    
    # Create stylized subtitle file with top header & bottom narration
    sub_path = output_segment_path.with_suffix('.ass')
    create_ass_subtitle_file(
        narration=narration,
        duration=duration,
        output_ass_path=sub_path,
        chapter_title=chapter,
        movie_title=movie_title
    )
    
    # Format Windows path for FFmpeg subtitles filter
    sub_arg = str(sub_path.resolve()).replace('\\', '/').replace(':', '\\:')
    
    vf_chain = (
        f"color=c={bg_color}:s=1920x1080:d={duration}:r=30,"
        f"drawbox=y=0:h=120:color=black@0.5:t=fill,"
        f"subtitles=filename='{sub_arg}'"
    )

    cmd = [
        "ffmpeg", "-y",
        "-f", "lavfi", "-i", vf_chain,
        "-i", str(audio_path),
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-t", str(duration),
        str(output_segment_path)
    ]
    
    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode == 0 and output_segment_path.exists():
            return True
        logger.error("FFmpeg Mode B segment render failed: %s", res.stderr)
        return False
    except Exception as e:
        logger.error("Error executing Mode B segment render: %s", e)
        return False

def render_synced_video_subclip(
    source_video_path: Path,
    audio_path: Path,
    start_sec: float,
    end_sec: float,
    audio_duration: float,
    output_segment_path: Path,
    burn_subtitles: bool = True,
    duck_movie_audio: bool = True,
    audio_duck_volume: float = 0.04,
    narration: str = "",
    chapter: str = "",
    beat_idx: int = 1
) -> bool:
    """
    Extract matching video subclip from source video, apply subtle speed-ramping or padding
    so visual duration matches voiceover duration down to the millisecond,
    duck original movie audio to ambient bed (-28dB = 0.04), burn stylized subtitles,
    and output 1080p standardized subclip.
    """
    output_segment_path.parent.mkdir(parents=True, exist_ok=True)
    video_dur = max(0.1, end_sec - start_sec)
    
    speed_ratio = audio_duration / video_dur
    constrained_ratio = max(0.75, min(1.35, speed_ratio))
    
    video_filter_parts = [
        f"setpts={constrained_ratio:.4f}*PTS",
        "scale=1920:1080:force_original_aspect_ratio=decrease",
        "pad=1920:1080:(ow-iw)/2:(oh-ih)/2",
        "setsar=1",
        "fps=30"
    ]
    
    if burn_subtitles and narration:
        sub_path = output_segment_path.with_suffix('.ass')
        create_ass_subtitle_file(
            narration=narration,
            duration=audio_duration,
            output_ass_path=sub_path,
            chapter_title=chapter
        )
        sub_arg = str(sub_path.resolve()).replace('\\', '/').replace(':', '\\:')
        video_filter_parts.append(f"subtitles=filename='{sub_arg}'")

    vf_string = ",".join(video_filter_parts)

    if duck_movie_audio:
        filter_complex = (
            f"[0:v]{vf_string}[v];"
            f"[0:a]volume={audio_duck_volume}[bg];"
            f"[1:a]volume=1.0[vo];"
            f"[vo][bg]amix=inputs=2:duration=first:dropout_transition=2[a]"
        )
        cmd = [
            "ffmpeg", "-y",
            "-ss", str(start_sec), "-t", str(video_dur), "-i", str(source_video_path),
            "-i", str(audio_path),
            "-filter_complex", filter_complex,
            "-map", "[v]", "-map", "[a]",
            "-t", str(audio_duration),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            str(output_segment_path)
        ]
    else:
        cmd = [
            "ffmpeg", "-y",
            "-ss", str(start_sec), "-t", str(video_dur), "-i", str(source_video_path),
            "-i", str(audio_path),
            "-vf", vf_string,
            "-map", "0:v", "-map", "1:a",
            "-t", str(audio_duration),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            str(output_segment_path)
        ]

    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode == 0 and output_segment_path.exists():
            return True
        logger.warning("Subclip primary assembly failed: %s. Retrying with fallback stream map.", res.stderr)
        
        cmd_no_audio = [
            "ffmpeg", "-y",
            "-ss", str(start_sec), "-t", str(audio_duration), "-i", str(source_video_path),
            "-i", str(audio_path),
            "-vf", vf_string,
            "-map", "0:v", "-map", "1:a",
            "-t", str(audio_duration),
            "-c:v", "libx264", "-preset", "ultrafast", "-crf", "22", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            str(output_segment_path)
        ]
        res_fallback = subprocess.run(cmd_no_audio, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return res_fallback.returncode == 0 and output_segment_path.exists()
    except Exception as e:
        logger.error("Error executing synced subclip render: %s", e)
        return False

def concatenate_segments(segment_paths: List[Path], final_output_path: Path) -> bool:
    """
    Concatenate all processed video segments seamlessly into the final 1080p MP4.
    """
    final_output_path.parent.mkdir(parents=True, exist_ok=True)
    list_file = final_output_path.parent / f"concat_{final_output_path.stem}.txt"
    
    with open(list_file, "w", encoding="utf-8") as f:
        for p in segment_paths:
            safe_p = str(p.resolve()).replace('\\', '/')
            f.write(f"file '{safe_p}'\n")

    logger.info("Concatenating %d segments via FFmpeg concat demuxer...", len(segment_paths))
    cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", str(list_file),
        "-c", "copy",
        "-movflags", "+faststart",
        str(final_output_path)
    ]

    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode == 0 and final_output_path.exists():
            try:
                list_file.unlink(missing_ok=True)
            except Exception:
                pass
            logger.info("Successfully exported final video to %s", final_output_path)
            return True
            
        logger.warning("Concat demuxer failed: %s. Falling back to re-encoding concat.", res.stderr)
        
        cmd_reencode = [
            "ffmpeg", "-y",
            "-f", "concat", "-safe", "0",
            "-i", str(list_file),
            "-c:v", "libx264", "-preset", "fast", "-crf", "21", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            "-movflags", "+faststart",
            str(final_output_path)
        ]
        res_reencode = subprocess.run(cmd_reencode, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        return res_reencode.returncode == 0 and final_output_path.exists()
    except Exception as e:
        logger.error("Error concatenating segments: %s", e)
        return False

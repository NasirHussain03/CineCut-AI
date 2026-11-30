import os
import re
import json
import logging
import subprocess
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import srt

logger = logging.getLogger("cinecut.ingestion")

def format_timestamp(seconds: float) -> str:
    """Convert float seconds to HH:MM:SS.mmm format"""
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = seconds % 60
    return f"{hrs:02d}:{mins:02d}:{secs:06.3f}"

def parse_timestamp_to_seconds(tc: str) -> float:
    """Convert HH:MM:SS,mmm or HH:MM:SS.mmm or HH:MM:SS or MM:SS to float seconds"""
    if not tc:
        return 0.0
    tc = tc.strip().replace(',', '.')
    parts = tc.split(':')
    try:
        if len(parts) == 3:
            return float(parts[0]) * 3600 + float(parts[1]) * 60 + float(parts[2])
        elif len(parts) == 2:
            return float(parts[0]) * 60 + float(parts[1])
        else:
            return float(parts[0])
    except ValueError:
        return 0.0

def get_media_duration(file_path: Path) -> float:
    """Use ffprobe to query exact media duration in seconds"""
    try:
        cmd = [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(file_path)
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        return float(res.stdout.strip())
    except Exception as e:
        logger.warning("ffprobe get_media_duration failed on %s: %s", file_path, e)
        return 0.0

def extract_audio_track(video_path: Path, output_wav_path: Path) -> bool:
    """Extract 16kHz mono audio from video file using FFmpeg"""
    try:
        cmd = [
            "ffmpeg", "-y", "-i", str(video_path),
            "-vn", "-acodec", "pcm_s16le", "-ar", "16000", "-ac", "1",
            str(output_wav_path)
        ]
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode == 0 and output_wav_path.exists():
            return True
        logger.error("FFmpeg audio extraction failed: %s", res.stderr)
        return False
    except Exception as e:
        logger.error("Error executing FFmpeg audio extraction: %s", e)
        return False

def parse_srt_file(srt_path: Path) -> List[Dict[str, Any]]:
    """Parse a .srt subtitle file into time-coded dialogue chunks"""
    results = []
    try:
        with open(srt_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
        subtitles = list(srt.parse(content))
        for sub in subtitles:
            start_sec = sub.start.total_seconds()
            end_sec = sub.end.total_seconds()
            text = sub.content.replace('\n', ' ').strip()
            # Clean formatting tags like <i>, <b>, etc.
            text = re.sub(r'<[^>]+>', '', text)
            if text:
                results.append({
                    "start_sec": start_sec,
                    "end_sec": end_sec,
                    "start_tc": format_timestamp(start_sec),
                    "end_tc": format_timestamp(end_sec),
                    "text": text
                })
    except Exception as e:
        logger.error("Error parsing SRT file %s: %s", srt_path, e)
    return results

def detect_scenes_pyscenedetect(video_path: Path, min_scene_len_sec: float = 2.0) -> List[Dict[str, Any]]:
    """
    Run PySceneDetect ContentDetector on the source video.
    Falls back to FFmpeg scene filter or adaptive uniform scene windowing if PySceneDetect fails.
    """
    scenes = []
    try:
        from scenedetect import detect, ContentDetector, AdaptiveDetector
        logger.info("Running PySceneDetect ContentDetector on %s...", video_path.name)
        scene_list = detect(str(video_path), ContentDetector(threshold=27.0, min_scene_len=int(min_scene_len_sec * 24)))
        for idx, (start_time, end_time) in enumerate(scene_list):
            s_sec = start_time.get_seconds()
            e_sec = end_time.get_seconds()
            scenes.append({
                "scene_idx": idx + 1,
                "start_sec": round(s_sec, 3),
                "end_sec": round(e_sec, 3),
                "start_tc": format_timestamp(s_sec),
                "end_tc": format_timestamp(e_sec),
                "duration": round(e_sec - s_sec, 3),
                "dialogue": "",
                "visual_summary": f"Scene {idx + 1}: Shot sequence ({format_timestamp(s_sec)} - {format_timestamp(e_sec)})"
            })
        logger.info("PySceneDetect found %d scenes.", len(scenes))
    except Exception as e:
        logger.warning("PySceneDetect error or unavailable: %s. Using fallback scene segmenter.", e)
    
    # Fallback if no scenes detected or video is short / detection failed
    if not scenes:
        total_dur = get_media_duration(video_path)
        if total_dur <= 0:
            total_dur = 60.0
        # Divide into sensible 15-30 second dynamic scene intervals
        step = min(30.0, max(5.0, total_dur / 15.0))
        cur = 0.0
        idx = 1
        while cur < total_dur:
            nxt = min(total_dur, cur + step)
            scenes.append({
                "scene_idx": idx,
                "start_sec": round(cur, 3),
                "end_sec": round(nxt, 3),
                "start_tc": format_timestamp(cur),
                "end_tc": format_timestamp(nxt),
                "duration": round(nxt - cur, 3),
                "dialogue": "",
                "visual_summary": f"Scene {idx}: Cinematic sequence ({format_timestamp(cur)} - {format_timestamp(nxt)})"
            })
            cur = nxt
            idx += 1
            
    return scenes

def transcribe_audio_whisper(audio_path: Path, model_size: str = "base") -> List[Dict[str, Any]]:
    """
    Transcribe audio using faster-whisper.
    Gracefully handles environments where faster-whisper is loading or unavailable.
    """
    results = []
    try:
        from faster_whisper import WhisperModel
        logger.info("Initializing faster-whisper (model=%s, device=cpu, compute_type=int8)...", model_size)
        model = WhisperModel(model_size, device="cpu", compute_type="int8")
        segments, info = model.transcribe(str(audio_path), beam_size=3)
        for seg in segments:
            text = seg.text.strip()
            if text:
                results.append({
                    "start_sec": round(seg.start, 3),
                    "end_sec": round(seg.end, 3),
                    "start_tc": format_timestamp(seg.start),
                    "end_tc": format_timestamp(seg.end),
                    "text": text
                })
        logger.info("faster-whisper transcribed %d dialogue segments.", len(results))
        return results
    except Exception as e:
        logger.warning("faster-whisper transcription encountered: %s. Proceeding with audio-based fallback.", e)
        return []

def fuse_scenes_and_dialogue(scenes: List[Dict[str, Any]], dialogue_items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Match each scene with dialogue lines falling within its interval.
    Builds the consolidated Scene & Timestamp Index.
    """
    for sc in scenes:
        s_start = sc["start_sec"]
        s_end = sc["end_sec"]
        
        matching_texts = []
        for d in dialogue_items:
            mid = (d["start_sec"] + d["end_sec"]) / 2.0
            if (s_start <= mid <= s_end) or (d["start_sec"] >= s_start and d["end_sec"] <= s_end):
                matching_texts.append(d["text"])
            elif d["start_sec"] < s_end and d["end_sec"] > s_start:
                matching_texts.append(d["text"])
                
        if matching_texts:
            sc["dialogue"] = " ".join(matching_texts)
        else:
            sc["dialogue"] = "(Ambient score / Visual narrative)"
            
    return scenes

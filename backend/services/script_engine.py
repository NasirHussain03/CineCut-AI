import json
import logging
import re
from typing import List, Dict, Any, Optional
from config import WORDS_PER_MINUTE, GOOGLE_API_KEY
from services.ingestion import format_timestamp, parse_timestamp_to_seconds

logger = logging.getLogger("cinecut.script_engine")

def clean_json_text(text: str) -> str:
    """Extract and parse clean JSON from LLM text output"""
    text = text.strip()
    # Match markdown code block ```json ... ```
    match = re.search(r'```(?:json)?\s*([\s\S]*?)\s*```', text)
    if match:
        text = match.group(1).strip()
    return text

def generate_master_recap_script(
    movie_title: str,
    mode: str,
    scenes: List[Dict[str, Any]],
    text_plot: Optional[str] = None,
    api_key: Optional[str] = None,
    total_duration_sec: float = 0.0
) -> List[Dict[str, Any]]:
    """
    Stage 1: Master Analysis Engine
    Generate a comprehensive ~20-30 minute Master Recap Script (~3,000 to 4,200 words)
    structured in chronological narrative beats, strictly bound to verified [start_time, end_time]
    intervals from the source video (or synthetic beats for Mode B).
    """
    active_key = api_key or GOOGLE_API_KEY
    target_words = 3500

    # Prepare scene timeline digest for prompt
    timeline_summary = []
    for sc in scenes[:80]: # keep top/distributed scenes within prompt context
        s_tc = sc.get("start_tc", "00:00:00")
        e_tc = sc.get("end_tc", "00:01:00")
        diag = sc.get("dialogue", "").strip()[:200]
        vis = sc.get("visual_summary", "").strip()
        timeline_summary.append(f"[{s_tc} - {e_tc}] {vis} | Dialogue: {diag}")

    timeline_str = "\n".join(timeline_summary)
    
    prompt = f"""You are a Principal NLE Film Editor and Lead Movie Recap Screenwriter for YouTube.
Generate an exhaustive, highly engaging, 20-30 minute Master Movie Recap Script (~3,500 words total) for:
Movie Title: "{movie_title}"
Mode: {mode}
Plot Context: {text_plot or 'Analyze the scenes and dialogue sequence.'}

Scene & Timestamp Index from Video:
{timeline_str}

CRITICAL RULES:
1. Divide the recap into 18 to 26 chronological narrative beats covering the complete 5-act structure:
   - Act I: Hook & Prologue
   - Act II: Inciting Incident & Setup
   - Act III: Rising Action, Midpoint, and Obstacles
   - Act IV: The Climax & Crisis
   - Act V: Resolution, Twists, and Aftermath
2. For each beat, assign strictly verified 'start_tc' (HH:MM:SS) and 'end_tc' (HH:MM:SS) that match the real footage timestamps.
3. Narration must be written in dramatic, punchy YouTube recap narrator voice (third person present/past, vivid, suspenseful, captivating).
4. Provide an 'importance_score' between 1 and 10 (10 = crucial plot twist or climax; 5 = character development).
5. Output MUST be ONLY valid JSON array with no conversational markdown around it.

JSON Format:
[
  {{
    "beat_idx": 1,
    "chapter": "Act I: Hook & Prologue",
    "start_tc": "00:00:00",
    "end_tc": "00:01:30",
    "narration": "Full narrator script for this beat...",
    "importance_score": 9,
    "visual_hint": "Establishing shot of protagonist..."
  }}
]
"""

    if active_key:
        try:
            logger.info("Calling Gemini API (gemini-2.5-flash) for Master Recap Script...")
            from google import genai
            from google.genai import types
            
            client = genai.Client(api_key=active_key)
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.7,
                    response_mime_type="application/json"
                )
            )
            raw_text = clean_json_text(response.text)
            beats_data = json.loads(raw_text)
            if isinstance(beats_data, list) and len(beats_data) > 0:
                # Add calculated seconds
                for idx, b in enumerate(beats_data):
                    b["beat_idx"] = idx + 1
                    b["start_sec"] = parse_timestamp_to_seconds(b["start_tc"])
                    b["end_sec"] = parse_timestamp_to_seconds(b["end_tc"])
                    if b["end_sec"] <= b["start_sec"]:
                        b["end_sec"] = b["start_sec"] + 30.0
                logger.info("Successfully generated %d master beats with Gemini.", len(beats_data))
                return beats_data
        except Exception as e:
            logger.warning("Gemini API call failed: %s. Falling back to local cinematic narrative engine.", e)

    # Heuristic Local Cinematic Narrative Generator
    logger.info("Running local cinematic Master Script generator...")
    return _generate_local_master_beats(movie_title, scenes, text_plot, total_duration_sec)

def _generate_local_master_beats(
    movie_title: str,
    scenes: List[Dict[str, Any]],
    text_plot: Optional[str],
    total_duration_sec: float
) -> List[Dict[str, Any]]:
    """Generates a rich, structured 20-beat master recap script locally"""
    acts = [
        ("Act I: Hook & World Introduction", 9),
        ("Act I: The Inciting Incident", 8),
        ("Act II: The Journey Begins", 7),
        ("Act II: First Major Obstacle", 7),
        ("Act II: Allies and Enmities", 6),
        ("Act II: Rising Stakes & Discovery", 8),
        ("Act III: The Midpoint Turning Point", 9),
        ("Act III: The Trap is Sprung", 8),
        ("Act III: The Desperate Plan", 7),
        ("Act III: Ticking Clock Countdown", 8),
        ("Act IV: The Calm Before the Storm", 6),
        ("Act IV: Breach and Infiltration", 9),
        ("Act IV: The Ultimate Showdown", 10),
        ("Act IV: Sacrifices Made", 9),
        ("Act IV: The Final Stroke", 10),
        ("Act V: The Dust Settles", 8),
        ("Act V: Unveiling the Final Secret", 9),
        ("Act V: Resolution & Farewell", 7),
        ("Act V: The New Dawn", 7),
        ("Act V: Epilogue & Narrative Conclusion", 8)
    ]
    
    total_scenes = len(scenes)
    beats = []
    
    # Story arc narration templates for captivating recap tone
    templates = [
        f"The story of {movie_title} begins with an ominous silence before plunging us directly into the heart of the action.",
        f"We are introduced to our lead figure, who is navigating a world on the brink of profound upheaval.",
        f"A sudden turn of events shatters whatever illusion of safety our characters had left.",
        f"With time running desperately short, a difficult decision must be made that will alter the course of everything.",
        f"New revelations emerge, forcing our heroes to question who can truly be trusted in this high-stakes conflict.",
        f"As tensions simmer, each step forward leads directly into a meticulously engineered trap.",
        f"At the midpoint, the true scale of the adversary's grand plan is laid bare for all to witness.",
        f"Consequences escalate rapidly as unexpected casualties push the narrative toward its boiling point.",
        f"A desperate counter-strategy is drawn up in secret, betting everything on a razor-thin margin of error.",
        f"Every second counts as alarms blare and the inevitable confrontation draws inexorably closer.",
        f"A brief moment of introspection reminds us of what is truly at stake before the storm breaks.",
        f"Infiltration commences under the cover of chaos, with danger lurking around every single corridor.",
        f"The confrontation reaches its crescendo in a brutal test of resolve, wits, and sheer survival.",
        f"Just when victory appears tantalizingly close, an unexpected complication threatens to wipe out everything.",
        f"Pushing through sheer exhaustion, our protagonist executes the decisive maneuver that seals their fate.",
        f"As the battlefield quiets, the true psychological toll of the conflict begins to dawn upon the survivors.",
        f"One final piece of the puzzle falls into place, reframing the journey in an entirely new light.",
        f"Reconciliations and farewells are exchanged as the remnants of the broken world begin to heal.",
        f"The aftermath leaves a lingering testament to the courage and sacrifices made along the way.",
        f"In the final moments of {movie_title}, we are left with a powerful closing reflection on survival and destiny."
    ]

    for i, (act_name, score) in enumerate(acts):
        # Map proportionally to scene intervals
        if total_scenes > 0:
            s_idx = min(total_scenes - 1, int((i / len(acts)) * total_scenes))
            e_idx = min(total_scenes - 1, s_idx + 1)
            sc_start = scenes[s_idx]["start_sec"]
            sc_end = max(sc_start + 15.0, scenes[e_idx]["end_sec"])
            s_tc = scenes[s_idx]["start_tc"]
            e_tc = format_timestamp(sc_end)
            dialogue_snippet = scenes[s_idx].get("dialogue", "")
        else:
            sc_start = i * 45.0
            sc_end = (i + 1) * 45.0
            s_tc = format_timestamp(sc_start)
            e_tc = format_timestamp(sc_end)
            dialogue_snippet = ""

        narration = templates[i]
        if text_plot and i == 0:
            narration += f" Context: {text_plot[:180]}."
        elif dialogue_snippet and dialogue_snippet != "(Ambient score / Visual narrative)":
            narration += f" In this moment, the characters exchange critical words: \"{dialogue_snippet[:120]}\"."

        beats.append({
            "beat_idx": i + 1,
            "chapter": act_name,
            "start_tc": s_tc,
            "end_tc": e_tc,
            "start_sec": round(sc_start, 3),
            "end_sec": round(sc_end, 3),
            "narration": narration,
            "importance_score": score,
            "visual_hint": f"Key cinematic visual for {act_name}"
        })

    return beats

def trim_master_script_to_duration(
    master_beats: List[Dict[str, Any]],
    target_minutes: int,
    movie_title: str = "Movie",
    api_key: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Stage 2: Dynamic Duration Trimming Engine
    Condense or expand Master Script to match target minutes (2, 5, 10, 15, 20, 30 min)
    at 145 Words Per Minute (WPM).
    Target Word Count = target_minutes * 145.
    Preserves 5-act narrative flow (Hook -> Inciting Incident -> Rising Action -> Climax -> Resolution).
    """
    target_word_count = target_minutes * WORDS_PER_MINUTE
    active_key = api_key or GOOGLE_API_KEY
    
    # Target beat counts depending on duration
    # 2m: 4-5 beats (~60-70 words/beat)
    # 5m: 8-10 beats (~75-90 words/beat)
    # 10m: 14-16 beats (~90-105 words/beat)
    # 15m: 18-20 beats (~110-120 words/beat)
    # 20m: 20-22 beats (~130-145 words/beat)
    # 30m: 22-26 beats (~160-180 words/beat)
    beat_count_map = {2: 4, 5: 8, 10: 14, 15: 18, 20: 20, 30: len(master_beats)}
    target_beat_count = beat_count_map.get(target_minutes, 10)

    # Sort and filter beats prioritizing importance scores while preserving chronological order
    if len(master_beats) > target_beat_count:
        # Guarantee first and last beats (Hook and Resolution)
        first_beat = master_beats[0]
        last_beat = master_beats[-1]
        
        middle_beats = master_beats[1:-1]
        # Sort middle beats by importance descending
        sorted_middle = sorted(middle_beats, key=lambda x: x.get("importance_score", 5), reverse=True)
        selected_middle = sorted_middle[:(target_beat_count - 2)]
        # Re-sort chronologically by start_sec
        selected_beats = sorted([first_beat] + selected_middle + [last_beat], key=lambda x: x["start_sec"])
    else:
        selected_beats = list(master_beats)

    # Calculate target words per beat
    num_selected = len(selected_beats)
    words_per_beat = max(25, int(target_word_count / num_selected))

    # LLM condensation if key available
    if active_key:
        try:
            logger.info("Calling Gemini to dynamically condense script to %d min (%d words)...", target_minutes, target_word_count)
            from google import genai
            from google.genai import types
            
            client = genai.Client(api_key=active_key)
            prompt = f"""You are a professional film recap editor. Condense this movie recap script to fit exactly {target_minutes} minutes of voiceover.
Speaking rate is calibrated at 145 words per minute.
Total target words for the whole script: {target_word_count} words (~{words_per_beat} words per beat).

Selected Master Beats to rewrite:
{json.dumps(selected_beats, indent=2)}

INSTRUCTIONS:
1. Rewrite the 'narration' field of each beat so the pacing is punchy and captivating.
2. The sum of all words in 'narration' across all beats must be approximately {target_word_count} words.
3. Keep the exact 'start_tc', 'end_tc', 'start_sec', and 'end_sec' unchanged to maintain visual sync.
4. Output strictly a JSON array with the rewritten beats.
"""
            res = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.6,
                    response_mime_type="application/json"
                )
            )
            raw = clean_json_text(res.text)
            parsed = json.loads(raw)
            if isinstance(parsed, list) and len(parsed) > 0:
                for idx, b in enumerate(parsed):
                    b["beat_idx"] = idx + 1
                    b["duration_minutes"] = target_minutes
                return parsed
        except Exception as e:
            logger.warning("Gemini script trimming failed: %s. Using algorithmic trimming.", e)

    # Algorithmic Condensation / Expansion
    trimmed_beats = []
    for idx, b in enumerate(selected_beats):
        orig_narration = b["narration"]
        words = orig_narration.split()
        
        if len(words) > words_per_beat:
            # Condense by taking key clauses
            condensed = " ".join(words[:words_per_beat])
            if not condensed.endswith('.'):
                condensed += "."
        elif len(words) < int(words_per_beat * 0.7):
            # Expand with narrative intensity
            condensed = orig_narration + f" As the situation deepens, the consequences reverberate across every corner of the conflict, leaving no room for error."
        else:
            condensed = orig_narration

        trimmed_beats.append({
            "beat_idx": idx + 1,
            "chapter": b.get("chapter", f"Beat {idx + 1}"),
            "start_tc": b["start_tc"],
            "end_tc": b["end_tc"],
            "start_sec": b["start_sec"],
            "end_sec": b["end_sec"],
            "narration": condensed,
            "duration_minutes": target_minutes,
            "audio_path": "",
            "audio_duration": 0.0,
            "video_clip_path": ""
        })

    return trimmed_beats

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class ProjectCreateRequest(BaseModel):
    title: str = Field(..., description="Movie or project title")
    mode: str = Field("video", description="'video' for uploaded footage or 'text' for text-only synopsis")
    text_plot: Optional[str] = Field(None, description="Plot synopsis or script when running in text mode")
    target_duration_minutes: int = Field(10, description="Target duration in minutes (2, 5, 10, 15, 20, 30)")
    tts_voice: str = Field("en-US-ChristopherNeural", description="Neural TTS voice ID")
    burn_subtitles: bool = Field(True, description="Whether to burn stylized subtitles onto the video")
    duck_movie_audio: bool = Field(True, description="Whether to duck original movie audio (-28dB ambient bed) or mute")

class ProjectResponse(BaseModel):
    id: str
    title: str
    mode: str
    source_video_path: Optional[str] = None
    source_srt_path: Optional[str] = None
    text_plot: Optional[str] = None
    duration_seconds: float = 0.0
    target_duration_minutes: int = 10
    tts_voice: str = "en-US-ChristopherNeural"
    burn_subtitles: bool = True
    duck_movie_audio: bool = True
    audio_duck_volume: float = 0.04
    final_video_path: Optional[str] = None
    created_at: str
    updated_at: str

class SceneItem(BaseModel):
    id: Optional[int] = None
    project_id: str
    scene_idx: int
    start_tc: str
    end_tc: str
    start_sec: float
    end_sec: float
    duration: float
    dialogue: str = ""
    visual_summary: str = ""

class MasterBeatItem(BaseModel):
    id: Optional[int] = None
    project_id: str
    beat_idx: int
    chapter: str = "Act I"
    narration: str
    start_tc: str
    end_tc: str
    start_sec: float
    end_sec: float
    importance_score: int = 5
    visual_hint: str = ""

class WorkingBeatItem(BaseModel):
    id: Optional[int] = None
    project_id: str
    duration_minutes: int
    beat_idx: int
    chapter: str = "Act I"
    narration: str
    start_tc: str
    end_tc: str
    start_sec: float
    end_sec: float
    audio_path: Optional[str] = ""
    audio_duration: Optional[float] = 0.0
    video_clip_path: Optional[str] = ""

class UpdateWorkingBeatsRequest(BaseModel):
    beats: List[WorkingBeatItem]

class TrimScriptRequest(BaseModel):
    duration_minutes: int = Field(..., description="Target duration in minutes (2, 5, 10, 15, 20, 30)")

class RenderRequest(BaseModel):
    duration_minutes: int = Field(..., description="Target duration in minutes")
    burn_subtitles: Optional[bool] = None
    duck_movie_audio: Optional[bool] = None
    tts_voice: Optional[str] = None

class JobStatusResponse(BaseModel):
    id: str
    project_id: str
    job_type: str
    status: str
    progress: float
    stage: str
    message: str
    result_path: Optional[str] = None
    error: Optional[str] = None
    created_at: str
    updated_at: str

class VoiceInfo(BaseModel):
    id: str
    name: str
    gender: str
    language: str = "English"
    category: str = "Deep English Narrators"
    description: str = ""
    sample_text: str = ""
    preview_url: str = ""

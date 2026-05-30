from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class Voice(BaseModel):
    id: str
    name: str
    style: str
    language: str = "zh-CN"
    sample_url: Optional[str] = None
    source: str = "preset"


class Avatar(BaseModel):
    id: str
    name: str
    role: str
    preview_url: Optional[str] = None
    source: str = "preset"


class CreateJobRequest(BaseModel):
    title: str = Field(default="AI 口播视频")
    script: str = Field(min_length=1)
    voice_id: str
    avatar_id: str
    mode: str = Field(default="quick", pattern="^(quick|advanced)$")
    aspect_ratio: str = Field(default="9:16")
    subtitle_enabled: bool = True
    background_style: str = "tech"


class Job(BaseModel):
    id: str
    title: str
    script: str
    voice_id: str
    avatar_id: str
    mode: str
    aspect_ratio: str
    subtitle_enabled: bool
    background_style: str
    status: str
    progress: int = 0
    message: str = "等待开始"
    video_url: Optional[str] = None
    audio_url: Optional[str] = None
    error: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class JobList(BaseModel):
    items: List[Job]

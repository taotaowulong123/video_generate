import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional

from .models import Avatar, Job, Voice


ROOT_DIR = Path(__file__).resolve().parents[2]
STORAGE_DIR = ROOT_DIR / "storage"
MEDIA_DIR = STORAGE_DIR / "media"
UPLOAD_DIR = MEDIA_DIR / "uploads"
OUTPUT_DIR = MEDIA_DIR / "outputs"
DB_FILE = STORAGE_DIR / "db.json"


PRESET_VOICES = [
    Voice(id="voice-news-female", name="新闻女声", style="清晰、稳重、适合资讯解说"),
    Voice(id="voice-host-male", name="主持声线", style="本地 mock 使用粤语 Sinji 占位，真实男声需接 TTS 服务"),
    Voice(id="voice-energy-female", name="活力台式女声", style="明亮、节奏快、适合短视频"),
]

PRESET_AVATARS = [
    Avatar(id="avatar-studio-female", name="演播室主持人", role="财经、新闻、课程讲解"),
    Avatar(id="avatar-tech-male", name="科技讲解员", role="产品介绍、技术科普"),
    Avatar(id="avatar-brand-assistant", name="品牌助理", role="营销、门店、私域视频"),
]


def ensure_storage() -> None:
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    if not DB_FILE.exists():
        _write_db({"jobs": {}, "voices": [], "avatars": []})


def _read_db() -> Dict:
    ensure_storage()
    with DB_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def _write_db(data: Dict) -> None:
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    with DB_FILE.open("w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2, default=str)


def list_voices() -> List[Voice]:
    data = _read_db()
    custom = [Voice(**item) for item in data.get("voices", [])]
    return PRESET_VOICES + custom


def get_voice(voice_id: str) -> Optional[Voice]:
    return next((voice for voice in list_voices() if voice.id == voice_id), None)


def add_voice(voice: Voice) -> Voice:
    data = _read_db()
    voices = [item for item in data.get("voices", []) if item["id"] != voice.id]
    voices.append(voice.model_dump())
    data["voices"] = voices
    _write_db(data)
    return voice


def list_avatars() -> List[Avatar]:
    data = _read_db()
    custom = [Avatar(**item) for item in data.get("avatars", [])]
    return PRESET_AVATARS + custom


def get_avatar(avatar_id: str) -> Optional[Avatar]:
    return next((avatar for avatar in list_avatars() if avatar.id == avatar_id), None)


def save_job(job: Job) -> Job:
    data = _read_db()
    data.setdefault("jobs", {})
    data["jobs"][job.id] = job.model_dump()
    _write_db(data)
    return job


def update_job(job_id: str, **updates) -> Optional[Job]:
    job = get_job(job_id)
    if job is None:
        return None
    payload = job.model_dump()
    payload.update(updates)
    payload["updated_at"] = datetime.utcnow()
    updated = Job(**payload)
    save_job(updated)
    return updated


def get_job(job_id: str) -> Optional[Job]:
    data = _read_db()
    payload = data.get("jobs", {}).get(job_id)
    if payload is None:
        return None
    return Job(**payload)


def list_jobs() -> List[Job]:
    data = _read_db()
    jobs = [Job(**item) for item in data.get("jobs", {}).values()]
    existing_jobs = [job for job in jobs if _job_has_existing_outputs(job)]
    return sorted(existing_jobs, key=lambda item: item.created_at, reverse=True)


def reconcile_jobs() -> Dict[str, int]:
    data = _read_db()
    jobs = data.get("jobs", {})
    kept = {}
    removed = 0
    for job_id, payload in jobs.items():
        job = Job(**payload)
        if _job_has_existing_outputs(job):
            kept[job_id] = payload
        else:
            removed += 1
    data["jobs"] = kept
    _write_db(data)
    return {"kept": len(kept), "removed": removed}


def _job_has_existing_outputs(job: Job) -> bool:
    if job.status != "succeeded":
        return False
    if not job.video_url:
        return False
    return _media_url_exists(job.video_url)


def _media_url_exists(url: str) -> bool:
    prefix = "/media/"
    if not url.startswith(prefix):
        return False
    path = MEDIA_DIR / url.removeprefix(prefix)
    return path.exists()

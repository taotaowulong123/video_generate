import uuid
from datetime import datetime

from . import store
from .models import CreateJobRequest, Job
from .providers.avatar_video import LocalMockAvatarVideoProvider
from .providers.tts import LocalMockTTSProvider


tts_provider = LocalMockTTSProvider()
avatar_provider = LocalMockAvatarVideoProvider()


def create_job(request: CreateJobRequest) -> Job:
    now = datetime.utcnow()
    job = Job(
        id=str(uuid.uuid4()),
        title=request.title,
        script=request.script,
        voice_id=request.voice_id,
        avatar_id=request.avatar_id,
        mode=request.mode,
        aspect_ratio=request.aspect_ratio,
        subtitle_enabled=request.subtitle_enabled,
        background_style=request.background_style,
        status="queued",
        progress=0,
        created_at=now,
        updated_at=now,
    )
    return store.save_job(job)


def run_generation(job_id: str) -> None:
    job = store.get_job(job_id)
    if job is None:
        return

    try:
        store.update_job(job_id, status="running", progress=12, message="准备声音与形象素材")
        voice = store.get_voice(job.voice_id)
        avatar = store.get_avatar(job.avatar_id)
        if voice is None:
            raise ValueError("声音不存在")
        if avatar is None:
            raise ValueError("形象不存在")

        output_dir = store.OUTPUT_DIR / job.id
        store.update_job(job_id, progress=36, message="生成指定音色音频")
        audio_path = tts_provider.synthesize(job, voice, output_dir)

        store.update_job(job_id, progress=68, message="驱动主持人口播视频")
        video_path = avatar_provider.render(job, voice, avatar, audio_path, output_dir)

        store.update_job(
            job_id,
            status="succeeded",
            progress=100,
            message="生成完成",
            audio_url=f"/media/outputs/{job.id}/{audio_path.name}",
            video_url=f"/media/outputs/{job.id}/{video_path.name}",
        )
    except Exception as exc:
        store.update_job(
            job_id,
            status="failed",
            progress=100,
            message="生成失败",
            error=str(exc),
        )

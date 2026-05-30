import uuid
from pathlib import Path

from fastapi import BackgroundTasks, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from . import pipeline, store
from .models import CreateJobRequest, Job, JobList, Voice


store.ensure_storage()

app = FastAPI(title="AI 口播视频生成系统", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/media", StaticFiles(directory=store.MEDIA_DIR), name="media")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/api/voices")
def voices():
    return {"items": store.list_voices()}


@app.post("/api/voices")
async def upload_voice_sample(file: UploadFile = File(...), name: str = "自定义声音"):
    suffix = Path(file.filename or "").suffix or ".wav"
    voice_id = f"voice-custom-{uuid.uuid4().hex[:10]}"
    target = store.UPLOAD_DIR / f"{voice_id}{suffix}"
    content = await file.read()
    target.write_bytes(content)

    voice = Voice(
        id=voice_id,
        name=name,
        style="用户上传音频样本，等待接入真实声音克隆服务",
        sample_url=f"/media/uploads/{target.name}",
        source="upload",
    )
    return store.add_voice(voice)


@app.get("/api/avatars")
def avatars():
    return {"items": store.list_avatars()}


@app.post("/api/jobs", response_model=Job)
def create_job(request: CreateJobRequest, background_tasks: BackgroundTasks):
    if store.get_voice(request.voice_id) is None:
        raise HTTPException(status_code=404, detail="声音不存在")
    if store.get_avatar(request.avatar_id) is None:
        raise HTTPException(status_code=404, detail="形象不存在")

    job = pipeline.create_job(request)
    background_tasks.add_task(pipeline.run_generation, job.id)
    return job


@app.get("/api/jobs", response_model=JobList)
def jobs():
    return JobList(items=store.list_jobs())


@app.get("/api/jobs/{job_id}", response_model=Job)
def job_detail(job_id: str):
    job = store.get_job(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail="任务不存在")
    return job


@app.post("/api/admin/storage/reconcile")
def reconcile_storage():
    return store.reconcile_jobs()

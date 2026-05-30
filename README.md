# AI 口播视频生成系统

这是一个用于复刻“AI 口播智能体”的全栈原型：前端使用 Next.js，后端使用 FastAPI。第一版目标是跑通从脚本、声音、主持人形象到生成任务的完整产品流程，并把真实 TTS / 数字人视频能力预留为可替换适配器。

## 技术栈

- 前端：Next.js + React + TypeScript + CSS
- 后端：FastAPI + Python
- 生成管线：provider adapter + ffmpeg mock renderer
- 开发存储：本地 JSON + 本地媒体目录
- 生产建议：PostgreSQL + Redis/Celery + S3/OSS/COS

## 目录

```text
frontend/      Next.js 创作台
backend/       FastAPI API 与生成管线
storage/       本地任务、上传、生成结果，运行后自动创建
```

## 本地运行

后端：

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

前端：

```bash
cd frontend
npm install
npm run dev
```

默认前端会请求 `http://localhost:8000`。如需修改：

```bash
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000 npm run dev
```

## 当前能力

- 创建口播视频生成任务
- 选择内置声音与主持人形象
- 查询任务状态与生成进度
- 使用 ffmpeg 生成 mock MP4 预览文件
- 上传音频样本并登记为自定义声音
- 保留 TTS / 数字人 provider 接口

## 接入真实模型

后端核心接口位于：

- `backend/app/providers/tts.py`
- `backend/app/providers/avatar_video.py`

可以把 mock provider 替换为：

- 声音克隆/TTS：ElevenLabs、火山引擎、MiniMax、OpenAI TTS、Azure TTS、CosyVoice、GPT-SoVITS
- 数字人视频：HeyGen、D-ID、硅基智能、腾讯智影、SadTalker、MuseTalk、Wav2Lip

推荐真实流程：

```text
文本脚本
  -> TTS provider 生成指定音色音频
  -> Avatar provider 使用音频驱动主持人口型
  -> ffmpeg 合成字幕、封面、背景、片尾
  -> 返回任务产物
```

## 注意

当前版本的生成结果是本地 mock 视频，用于验证产品流程和接口设计。要达到“指定声音真实口播 + 数字人嘴型同步”的生产效果，需要接入真实 TTS 与数字人模型或服务。

本地 mock 使用 macOS `say` 生成音频时，只能使用系统已经安装且可正常发声的声音。当前三个预设会尽量映射到不同的本地声音，但“主持声线”不等于真实普通话男声；真实音色、声音克隆和数字人口型同步仍需要接入正式 provider。

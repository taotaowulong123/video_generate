"use client";

import {
  Archive,
  Bot,
  Check,
  CircleUserRound,
  Clapperboard,
  FileText,
  Home,
  LoaderCircle,
  Mic2,
  Paperclip,
  Play,
  Settings2,
  Sparkles,
  UserPlus,
  Volume2
} from "lucide-react";
import { FormEvent, useEffect, useMemo, useState } from "react";

type Voice = {
  id: string;
  name: string;
  style: string;
  language: string;
  sample_url?: string;
  source: string;
};

type Avatar = {
  id: string;
  name: string;
  role: string;
  preview_url?: string;
  source: string;
};

type Job = {
  id: string;
  title: string;
  script: string;
  voice_id: string;
  avatar_id: string;
  mode: "quick" | "advanced";
  aspect_ratio: string;
  subtitle_enabled: boolean;
  background_style: string;
  status: "queued" | "running" | "succeeded" | "failed";
  progress: number;
  message: string;
  video_url?: string;
  audio_url?: string;
  error?: string;
};

const apiBase = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

const fallbackVoices: Voice[] = [
  { id: "voice-news-female", name: "新闻女声", style: "清晰、稳重、适合资讯解说", language: "zh-CN", source: "preset" },
  { id: "voice-host-male", name: "主持男声", style: "厚实、自然、适合知识口播", language: "zh-CN", source: "preset" },
  { id: "voice-energy-female", name: "活力女声", style: "明亮、节奏快、适合短视频", language: "zh-CN", source: "preset" }
];

const fallbackAvatars: Avatar[] = [
  { id: "avatar-studio-female", name: "演播室主持人", role: "财经、新闻、课程讲解", source: "preset" },
  { id: "avatar-tech-male", name: "科技讲解员", role: "产品介绍、技术科普", source: "preset" },
  { id: "avatar-brand-assistant", name: "品牌助理", role: "营销、门店、私域视频", source: "preset" }
];

export default function HomePage() {
  const [voices, setVoices] = useState<Voice[]>(fallbackVoices);
  const [avatars, setAvatars] = useState<Avatar[]>(fallbackAvatars);
  const [voiceId, setVoiceId] = useState(fallbackVoices[0].id);
  const [avatarId, setAvatarId] = useState(fallbackAvatars[0].id);
  const [mode, setMode] = useState<"quick" | "advanced">("quick");
  const [title, setTitle] = useState("今日科技观察");
  const [script, setScript] = useState(
    "大家好，欢迎来到今天的 AI 口播演示。这个系统可以根据指定声音、主持人形象和文案内容，自动生成一条适合短视频平台发布的解说视频。"
  );
  const [aspectRatio, setAspectRatio] = useState("9:16");
  const [subtitleEnabled, setSubtitleEnabled] = useState(true);
  const [job, setJob] = useState<Job | null>(null);
  const [recentJobs, setRecentJobs] = useState<Job[]>([]);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [apiError, setApiError] = useState("");

  const selectedVoice = useMemo(() => voices.find((voice) => voice.id === voiceId), [voiceId, voices]);
  const selectedAvatar = useMemo(() => avatars.find((avatar) => avatar.id === avatarId), [avatarId, avatars]);

  useEffect(() => {
    async function loadAssets() {
      try {
        const [voiceResponse, avatarResponse, jobsResponse] = await Promise.all([
          fetch(`${apiBase}/api/voices`),
          fetch(`${apiBase}/api/avatars`),
          fetch(`${apiBase}/api/jobs`)
        ]);
        if (voiceResponse.ok) {
          const data = await voiceResponse.json();
          setVoices(data.items);
          setVoiceId(data.items[0]?.id ?? fallbackVoices[0].id);
        }
        if (avatarResponse.ok) {
          const data = await avatarResponse.json();
          setAvatars(data.items);
          setAvatarId(data.items[0]?.id ?? fallbackAvatars[0].id);
        }
        if (jobsResponse.ok) {
          const data = await jobsResponse.json();
          setRecentJobs(data.items);
        }
      } catch {
        setApiError("后端未连接，当前展示前端交互样式。");
      }
    }
    loadAssets();
  }, []);

  useEffect(() => {
    if (!job || job.status === "succeeded" || job.status === "failed") {
      return;
    }
    const timer = window.setInterval(async () => {
      try {
        const response = await fetch(`${apiBase}/api/jobs/${job.id}`);
        if (response.ok) {
          const data = await response.json();
          setJob(data);
          setRecentJobs((items) => [data, ...items.filter((item) => item.id !== data.id)].slice(0, 8));
        }
      } catch {
        setApiError("无法读取任务进度，请检查 FastAPI 服务。");
      }
    }, 1600);
    return () => window.clearInterval(timer);
  }, [job]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setIsSubmitting(true);
    setApiError("");

    try {
      const response = await fetch(`${apiBase}/api/jobs`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title,
          script,
          voice_id: voiceId,
          avatar_id: avatarId,
          mode,
          aspect_ratio: aspectRatio,
          subtitle_enabled: subtitleEnabled,
          background_style: "tech"
        })
      });
      if (!response.ok) {
        throw new Error("任务创建失败");
      }
      const data = await response.json();
      setJob(data);
      setRecentJobs((items) => [data, ...items.filter((item) => item.id !== data.id)].slice(0, 5));
    } catch {
      setApiError("创建任务失败，请确认后端已启动。");
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <main className="app-shell">
      <section className="phone-frame" aria-label="AI 口播智能体">
        <header className="top-bar">
          <div className="brand-mark">
            <Bot size={24} />
          </div>
          <h1>极享AI口播智能体</h1>
          <div className="window-pill" aria-hidden="true">
            <span />
            <span />
            <span />
            <i />
            <b />
          </div>
        </header>

        <section className="hero-panel">
          <div className="particle-field" />
          <div className="hero-copy">
            <strong>AI</strong>
            <span>打造超级个体</span>
          </div>
          <button className="primary-cta" type="button" onClick={() => document.getElementById("creator-form")?.scrollIntoView()}>
            <Sparkles size={22} />
            立即创作
          </button>
        </section>

        <section className="mode-grid" aria-label="创作模式">
          <button className={`mode-card ${mode === "quick" ? "active" : ""}`} type="button" onClick={() => setMode("quick")}>
            <Sparkles size={30} />
            <span>快速创作</span>
            <small>一键生成 · 极速交付</small>
          </button>
          <button className={`mode-card cyan ${mode === "advanced" ? "active" : ""}`} type="button" onClick={() => setMode("advanced")}>
            <Settings2 size={30} />
            <span>高级创作</span>
            <small>全维深度定制 · 专业级</small>
          </button>
        </section>

        <section className="tools-section">
          <h2>创作工具</h2>
          <div className="tool-grid">
            <Tool icon={<Paperclip />} label="文案提取" />
            <Tool icon={<CircleUserRound />} label="形象定制" />
            <Tool icon={<Volume2 />} label="声音定制" />
            <Tool icon={<UserPlus />} label="形象管理" />
          </div>
        </section>

        <section className="creator-panel" id="creator-form">
          <div className="section-heading">
            <div>
              <p>视频生成</p>
              <h2>选择声音、形象与口播稿</h2>
            </div>
            <Clapperboard size={28} />
          </div>

          <form onSubmit={handleSubmit} className="creator-form">
            <label>
              <span>视频标题</span>
              <input value={title} onChange={(event) => setTitle(event.target.value)} maxLength={36} />
            </label>

            <label>
              <span>口播文案</span>
              <textarea value={script} onChange={(event) => setScript(event.target.value)} rows={6} />
            </label>

            <div className="field-pair">
              <label>
                <span>声音</span>
                <select value={voiceId} onChange={(event) => setVoiceId(event.target.value)}>
                  {voices.map((voice) => (
                    <option key={voice.id} value={voice.id}>
                      {voice.name}
                    </option>
                  ))}
                </select>
              </label>
              <label>
                <span>主持人</span>
                <select value={avatarId} onChange={(event) => setAvatarId(event.target.value)}>
                  {avatars.map((avatar) => (
                    <option key={avatar.id} value={avatar.id}>
                      {avatar.name}
                    </option>
                  ))}
                </select>
              </label>
            </div>

            <div className="segmented-control" aria-label="视频比例">
              {["9:16", "16:9", "1:1"].map((ratio) => (
                <button key={ratio} type="button" className={aspectRatio === ratio ? "selected" : ""} onClick={() => setAspectRatio(ratio)}>
                  {ratio}
                </button>
              ))}
            </div>

            <label className="toggle-row">
              <input type="checkbox" checked={subtitleEnabled} onChange={(event) => setSubtitleEnabled(event.target.checked)} />
              <span>自动合成字幕</span>
            </label>

            <div className="asset-summary">
              <div>
                <Mic2 size={18} />
                <span>{selectedVoice?.style}</span>
              </div>
              <div>
                <CircleUserRound size={18} />
                <span>{selectedAvatar?.role}</span>
              </div>
            </div>

            {apiError ? <p className="inline-alert">{apiError}</p> : null}

            <button className="submit-button" type="submit" disabled={isSubmitting || !script.trim()}>
              {isSubmitting ? <LoaderCircle className="spin" size={20} /> : <Play size={20} />}
              {isSubmitting ? "创建中" : "生成口播视频"}
            </button>
          </form>
        </section>

        <section className="job-panel">
          <div className="section-heading">
            <div>
              <p>任务中心</p>
              <h2>生成进度</h2>
            </div>
            <Archive size={28} />
          </div>

          {job ? (
            <div className="job-card">
              <div className="job-card-header">
                <span>{job.title}</span>
                <Status status={job.status} />
              </div>
              <div className="progress-track">
                <div style={{ width: `${job.progress}%` }} />
              </div>
              <p>{job.error ?? job.message}</p>
              {job.video_url ? (
                <>
                  <video className="preview-video" src={`${apiBase}${job.video_url}`} controls playsInline preload="metadata" />
                  <div className="media-actions">
                    <a className="video-link" href={`${apiBase}${job.video_url}`} target="_blank" rel="noreferrer">
                      <Play size={18} />
                      打开视频
                    </a>
                    {job.audio_url ? (
                      <a className="video-link ghost" href={`${apiBase}${job.audio_url}`} target="_blank" rel="noreferrer">
                        <Volume2 size={18} />
                        试听音频
                      </a>
                    ) : null}
                  </div>
                </>
              ) : null}
            </div>
          ) : (
            <div className="empty-job">
              <FileText size={26} />
              <span>提交任务后会在这里显示生成进度</span>
            </div>
          )}

          {recentJobs.length > 0 ? (
            <div className="recent-list">
              {recentJobs.slice(0, 5).map((item) => (
                <button key={item.id} className="recent-item" type="button" onClick={() => setJob(item)}>
                  <span>{item.title}</span>
                  <small>{statusLabel(item.status)}</small>
                </button>
              ))}
            </div>
          ) : null}
        </section>

        <nav className="bottom-nav" aria-label="底部导航">
          <a className="active" href="#">
            <Home />
            首页
          </a>
          <a href="#creator-form">
            <Archive />
            素材库
          </a>
          <a href="#creator-form">
            <CircleUserRound />
            我的
          </a>
        </nav>
      </section>
    </main>
  );
}

function Tool({ icon, label }: { icon: React.ReactNode; label: string }) {
  return (
    <button className="tool-card" type="button">
      {icon}
      <span>{label}</span>
    </button>
  );
}

function Status({ status }: { status: Job["status"] }) {
  return (
    <small className={`status ${status}`}>
      {status === "succeeded" ? <Check size={14} /> : status === "running" ? <LoaderCircle className="spin" size={14} /> : null}
      {statusLabel(status)}
    </small>
  );
}

function statusLabel(status: Job["status"]) {
  const map = {
    queued: "排队中",
    running: "生成中",
    succeeded: "已完成",
    failed: "失败"
  };
  return map[status];
}

import json
import shutil
import subprocess
from abc import ABC, abstractmethod
from pathlib import Path

from ..models import Avatar, Job, Voice
from .tts import estimate_duration


class AvatarVideoProvider(ABC):
    @abstractmethod
    def render(
        self,
        job: Job,
        voice: Voice,
        avatar: Avatar,
        audio_path: Path,
        output_dir: Path,
    ) -> Path:
        raise NotImplementedError


class LocalMockAvatarVideoProvider(AvatarVideoProvider):
    """ffmpeg based mock renderer. Replace with HeyGen/D-ID/Wav2Lip/MuseTalk."""

    def render(
        self,
        job: Job,
        voice: Voice,
        avatar: Avatar,
        audio_path: Path,
        output_dir: Path,
    ) -> Path:
        if not shutil.which("ffmpeg"):
            raise RuntimeError("ffmpeg is required for local mock video rendering")

        output_dir.mkdir(parents=True, exist_ok=True)
        video_path = output_dir / "result.mp4"
        title_file = output_dir / "title.txt"
        meta_file = output_dir / "meta.txt"
        subtitle_file = output_dir / "subtitle.txt"
        manifest_file = output_dir / "manifest.json"

        title_file.write_text(job.title[:36], encoding="utf-8")
        meta_file.write_text(f"{avatar.name} / {voice.name}", encoding="utf-8")
        subtitle_file.write_text(_subtitle_text(job.script), encoding="utf-8")
        manifest_file.write_text(
            json.dumps(
                {
                    "title": job.title,
                    "voice": voice.name,
                    "avatar": avatar.name,
                    "script": job.script,
                    "note": "This local ffmpeg build has no drawtext filter; text metadata is saved here.",
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

        width, height = _video_size(job.aspect_ratio)
        duration = estimate_duration(job.script)
        font = _font_path()
        filter_graph = _filter_graph(avatar.id, font, title_file, meta_file, subtitle_file)

        command = [
            "ffmpeg",
            "-y",
            "-f",
            "lavfi",
            "-i",
            f"color=c=0x0b0d1f:s={width}x{height}:d={duration}",
            "-i",
            str(audio_path),
            "-vf",
            filter_graph,
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-af",
            "loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100",
            "-c:a",
            "aac",
            "-ar",
            "44100",
            "-ac",
            "2",
            "-b:a",
            "160k",
            "-movflags",
            "+faststart",
            "-shortest",
            str(video_path),
        ]
        subprocess.run(command, check=True, timeout=180)
        return video_path


def _video_size(aspect_ratio: str) -> tuple:
    if aspect_ratio == "16:9":
        return 1920, 1080
    if aspect_ratio == "1:1":
        return 1080, 1080
    return 1080, 1920


def _font_path() -> str:
    candidates = [
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    return next((path for path in candidates if Path(path).exists()), "")


def _drawtext(font: str, text_file: Path, size: int, color: str, x: str, y: str) -> str:
    font_part = f"fontfile='{font}':" if font else ""
    return (
        "drawtext="
        f"{font_part}textfile='{text_file}':"
        f"fontcolor={color}:fontsize={size}:"
        f"line_spacing=14:x={x}:y={y}"
    )


def _filter_graph(
    avatar_id: str,
    font: str,
    title_file: Path,
    meta_file: Path,
    subtitle_file: Path,
) -> str:
    visual = _avatar_visual(avatar_id)
    filters = [
        "format=yuv420p",
        f"drawbox=x=0:y=0:w=iw:h=ih:color={visual['background']}@1:t=fill",
        f"drawbox=x=78:y=120:w=924:h=1500:color={visual['stage']}@0.92:t=fill",
        f"drawbox=x=108:y=180:w=864:h=520:color={visual['screen']}@0.82:t=fill",
        f"drawbox=x={visual['portrait_x']}:y=290:w=300:h=300:color={visual['primary']}@0.55:t=fill",
        f"drawbox=x={visual['core_x']}:y=335:w=210:h=210:color={visual['secondary']}@0.35:t=fill",
        f"drawbox=x={visual['desk_x']}:y=705:w=500:h=64:color={visual['accent']}@0.7:t=fill",
        f"drawbox=x=160:y=1140:w=760:h=220:color={visual['caption']}@0.88:t=fill",
        f"drawbox=x=180:y=1160:w=720:h=22:color={visual['accent']}@0.95:t=fill",
        f"drawbox=x={visual['badge_x']}:y=1420:w=170:h=170:color={visual['primary']}@0.28:t=fill",
    ]
    if _has_drawtext():
        filters.extend(
            [
                _drawtext(font, title_file, 66, "white", "(w-text_w)/2", "800"),
                _drawtext(font, meta_file, 34, "0x9aa7c7", "(w-text_w)/2", "890"),
                _drawtext(font, subtitle_file, 42, "0xffffff", "120", "1180"),
            ]
        )
    return ",".join(filters)


def _avatar_visual(avatar_id: str) -> dict:
    visuals = {
        "avatar-studio-female": {
            "background": "0x0b0d1f",
            "stage": "0x15182c",
            "screen": "0x20254a",
            "primary": "0x7c48ff",
            "secondary": "0x11d9ff",
            "accent": "0x13e5f2",
            "caption": "0x262947",
            "portrait_x": 390,
            "core_x": 435,
            "desk_x": 290,
            "badge_x": 455,
        },
        "avatar-tech-male": {
            "background": "0x06151a",
            "stage": "0x10262d",
            "screen": "0x183c45",
            "primary": "0x12d8a7",
            "secondary": "0xffd166",
            "accent": "0x6ee7b7",
            "caption": "0x14343b",
            "portrait_x": 250,
            "core_x": 295,
            "desk_x": 160,
            "badge_x": 145,
        },
        "avatar-brand-assistant": {
            "background": "0x1a1021",
            "stage": "0x2a1935",
            "screen": "0x482255",
            "primary": "0xff6f91",
            "secondary": "0xffc857",
            "accent": "0xff8fab",
            "caption": "0x3b2548",
            "portrait_x": 530,
            "core_x": 575,
            "desk_x": 420,
            "badge_x": 765,
        },
    }
    return visuals.get(avatar_id, visuals["avatar-studio-female"])


def _has_drawtext() -> bool:
    try:
        result = subprocess.run(
            ["ffmpeg", "-hide_banner", "-filters"],
            check=True,
            capture_output=True,
            text=True,
            timeout=30,
        )
        return " drawtext " in result.stdout
    except (subprocess.SubprocessError, OSError):
        return False


def _subtitle_text(script: str) -> str:
    cleaned = " ".join(script.strip().split())
    if len(cleaned) <= 54:
        return cleaned
    return cleaned[:54] + "..."

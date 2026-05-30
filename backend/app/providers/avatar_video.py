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
        filter_graph = _filter_graph(font, title_file, meta_file, subtitle_file)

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


def _filter_graph(font: str, title_file: Path, meta_file: Path, subtitle_file: Path) -> str:
    filters = [
        "format=yuv420p",
        "drawbox=x=0:y=0:w=iw:h=ih:color=0x0b0d1f@1:t=fill",
        "drawbox=x=78:y=120:w=924:h=1500:color=0x15182c@0.92:t=fill",
        "drawbox=x=108:y=180:w=864:h=520:color=0x20254a@0.82:t=fill",
        "drawbox=x=390:y=290:w=300:h=300:color=0x7c48ff@0.55:t=fill",
        "drawbox=x=435:y=335:w=210:h=210:color=0x11d9ff@0.35:t=fill",
        "drawbox=x=160:y=1140:w=760:h=220:color=0x262947@0.88:t=fill",
        "drawbox=x=180:y=1160:w=720:h=22:color=0x13e5f2@0.95:t=fill",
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

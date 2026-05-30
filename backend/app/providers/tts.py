import shutil
import subprocess
from abc import ABC, abstractmethod
from pathlib import Path

from ..models import Job, Voice


class TTSProvider(ABC):
    @abstractmethod
    def synthesize(self, job: Job, voice: Voice, output_dir: Path) -> Path:
        raise NotImplementedError


class LocalMockTTSProvider(TTSProvider):
    """Local placeholder TTS. Replace this class with a real voice clone API."""

    def synthesize(self, job: Job, voice: Voice, output_dir: Path) -> Path:
        output_dir.mkdir(parents=True, exist_ok=True)
        audio_path = output_dir / "voice.aiff"

        if shutil.which("say"):
            voice_hint = _mac_voice_hint(voice.id)
            command = ["say", "-o", str(audio_path)]
            if voice_hint:
                command.extend(["-v", voice_hint])
            command.append(job.script[:1200])
            try:
                subprocess.run(command, check=True, timeout=120)
                return audio_path
            except (subprocess.SubprocessError, OSError):
                pass

        fallback_path = output_dir / "voice.wav"
        duration = estimate_duration(job.script)
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-f",
                "lavfi",
                "-i",
                "sine=frequency=420:sample_rate=44100",
                "-t",
                str(duration),
                "-ac",
                "2",
                str(fallback_path),
            ],
            check=True,
            timeout=120,
        )
        return fallback_path


def estimate_duration(script: str) -> int:
    length = max(len(script.strip()), 40)
    return max(8, min(90, int(length / 5) + 4))


def _mac_voice_hint(voice_id: str) -> str:
    if "female" in voice_id:
        return "Tingting"
    if "male" in voice_id:
        return "Sin-ji"
    return ""

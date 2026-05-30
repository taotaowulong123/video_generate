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
            for voice_hint in _mac_voice_candidates(voice.id):
                if _run_say(job.script, audio_path, voice_hint):
                    return audio_path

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


def _mac_voice_candidates(voice_id: str) -> list:
    voice_map = {
        "voice-news-female": ["Tingting"],
        "voice-host-male": ["Sinji", "Tingting"],
        "voice-energy-female": ["Meijia", "Tingting"],
    }
    return voice_map.get(voice_id, ["Tingting"])


def _run_say(script: str, audio_path: Path, voice_hint: str) -> bool:
    command = ["say", "-o", str(audio_path), "-v", voice_hint, script[:1200]]
    try:
        subprocess.run(command, check=True, timeout=120)
    except (subprocess.SubprocessError, OSError):
        return False
    return _valid_audio_file(audio_path)


def _valid_audio_file(audio_path: Path) -> bool:
    try:
        return audio_path.exists() and audio_path.stat().st_size > 8_000
    except OSError:
        return False

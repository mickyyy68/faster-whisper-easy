from pathlib import Path
from typing import Union
import io


def format_duration(seconds: float) -> str:
    if seconds < 60:
        return f"{seconds:.1f}s"
    elif seconds < 3600:
        minutes = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{minutes}m {secs}s"
    else:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        return f"{hours}h {minutes}m {secs}s"


def format_file_size(size_bytes: int) -> str:
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024:
            return f"{size_bytes:.1f} {unit}"
        size_bytes = int(size_bytes / 1024)
    return f"{size_bytes:.1f} TB"


def get_audio_duration(audio_path: Union[str, Path]) -> float:
    import wave

    with wave.open(str(audio_path), "rb") as wf:
        frames = wf.getnframes()
        rate = wf.getframerate()
        return frames / rate


def save_output(content: str, output_path: Path, mode: str = "w") -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, mode, encoding="utf-8") as f:
        f.write(content)
    return output_path


def validate_audio_file(file_path: Union[str, Path]) -> bool:
    from pathlib import Path
    import wave

    path = Path(file_path)
    if not path.exists():
        return False

    try:
        with wave.open(str(path), "rb") as wf:
            return wf.getnchannels() > 0 and wf.getframerate() > 0
    except:
        return False


def sanitize_filename(filename: str) -> str:
    import re

    filename = re.sub(r"[^\w\s-]", "", filename)
    filename = re.sub(r"\s+", "_", filename)
    return filename.strip("-_")


def estimate_transcription_time(audio_duration: float, model_size: str) -> str:
    factors = {
        "tiny": 1,
        "tiny.en": 1,
        "base": 2,
        "base.en": 2,
        "small": 4,
        "small.en": 4,
        "medium": 10,
        "medium.en": 10,
        "large": 20,
        "large-v1": 20,
        "large-v2": 20,
        "large-v3": 20,
        "turbo": 3,
        "distil-large-v3": 12,
        "distil-medium.en": 5,
        "distil-small.en": 2,
    }

    factor = factors.get(model_size, 5)
    estimated_seconds = audio_duration / factor

    return format_duration(estimated_seconds)


def create_progress_bar(current: int, total: int, width: int = 40) -> str:
    percent = current / total if total > 0 else 1.0
    filled = int(width * percent)
    bar = "█" * filled + "░" * (width - filled)
    return f"[{bar}] {percent:.1%}"

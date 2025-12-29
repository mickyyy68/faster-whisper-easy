from pathlib import Path
from typing import Optional
import os
import yaml


def get_config_with_priority() -> dict:
    config_path = Path.cwd() / "config.yaml"

    if config_path.exists():
        with open(config_path, "r") as f:
            config = yaml.safe_load(f) or {}
    else:
        config = {}

    return {
        "model_size": config.get("model_size")
        or os.getenv("WHISPER_MODEL_SIZE", "small"),
        "device": config.get("device") or os.getenv("WHISPER_DEVICE", "cpu"),
        "compute_type": config.get("compute_type")
        or os.getenv("WHISPER_COMPUTE_TYPE", "int8"),
        "beam_size": config.get("beam_size") or int(os.getenv("BEAM_SIZE", "5")),
        "language": config.get("language") or os.getenv("LANGUAGE", "it"),
        "vad_filter": config.get(
            "vad_filter", os.getenv("VAD_FILTER", "False").lower() == "true"
        ),
        "vad_min_silence_ms": config.get("vad_min_silence_ms")
        or int(os.getenv("VAD_FILTER_MIN_SILENCE_DURATION_MS", "500")),
        "word_timestamps": config.get(
            "word_timestamps", os.getenv("WORD_TIMESTAMPS", "False").lower() == "true"
        ),
        "batch_size": config.get("batch_size") or int(os.getenv("BATCH_SIZE", "16")),
        "output_dir": config.get("output_dir")
        or os.getenv("OUTPUT_DIR", str(Path.cwd())),
    }


config = get_config_with_priority()

WHISPER_MODEL_SIZE = config["model_size"]
WHISPER_DEVICE = config["device"]
WHISPER_COMPUTE_TYPE = config["compute_type"]
BEAM_SIZE = config["beam_size"]
LANGUAGE = config["language"]
VAD_FILTER = config["vad_filter"]
VAD_FILTER_MIN_SILENCE_DURATION_MS = config["vad_min_silence_ms"]
WORD_TIMESTAMPS = config["word_timestamps"]
BATCH_SIZE = config["batch_size"]
OUTPUT_DIR = Path(config["output_dir"])

AUDIO_SAMPLE_RATE = 16000
AUDIO_CHANNELS = 1


def load_config(config_path: Optional[Path] = None) -> dict:
    if config_path is None:
        config_path = Path.cwd() / "config.yaml"

    if not config_path.exists():
        return {}

    with open(config_path, "r") as f:
        return yaml.safe_load(f) or {}


def apply_config(config: dict):
    global WHISPER_MODEL_SIZE, WHISPER_DEVICE, WHISPER_COMPUTE_TYPE
    global VAD_FILTER, VAD_FILTER_MIN_SILENCE_DURATION_MS
    global BEAM_SIZE, LANGUAGE, WORD_TIMESTAMPS, BATCH_SIZE, OUTPUT_DIR

    if "model_size" in config:
        WHISPER_MODEL_SIZE = config["model_size"]
    if "device" in config:
        WHISPER_DEVICE = config["device"]
    if "compute_type" in config:
        WHISPER_COMPUTE_TYPE = config["compute_type"]
    if "beam_size" in config:
        BEAM_SIZE = config["beam_size"]
    if "language" in config:
        LANGUAGE = config["language"]
    if "vad_filter" in config:
        VAD_FILTER = config["vad_filter"]
    if "vad_min_silence_ms" in config:
        VAD_FILTER_MIN_SILENCE_DURATION_MS = config["vad_min_silence_ms"]
    if "word_timestamps" in config:
        WORD_TIMESTAMPS = config["word_timestamps"]
    if "batch_size" in config:
        BATCH_SIZE = config["batch_size"]
    if "output_dir" in config:
        OUTPUT_DIR = Path(config["output_dir"])


def update_config_file(key: str, value, config_path: Optional[Path] = None) -> Path:
    if config_path is None:
        config_path = Path.cwd() / "config.yaml"

    if config_path.exists():
        with open(config_path, "r") as f:
            config = yaml.safe_load(f) or {}
    else:
        config = {}

    config[key] = value

    config_path.parent.mkdir(parents=True, exist_ok=True)
    with open(config_path, "w") as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)

    return config_path


def get_supported_models() -> list:
    return [
        "tiny",
        "tiny.en",
        "base",
        "base.en",
        "small",
        "small.en",
        "medium",
        "medium.en",
        "large",
        "large-v1",
        "large-v2",
        "large-v3",
        "turbo",
        "distil-large-v3",
        "distil-medium.en",
        "distil-small.en",
    ]


def is_valid_model(model_name: str) -> bool:
    return model_name in get_supported_models()


def get_supported_languages() -> list:
    return [
        ("auto", "Auto-detect language"),
        ("it", "Italian"),
        ("en", "English"),
        ("es", "Spanish"),
        ("fr", "French"),
        ("de", "German"),
        ("pt", "Portuguese"),
    ]


def is_valid_language(language_code: str) -> bool:
    return any(code == language_code for code, _ in get_supported_languages())

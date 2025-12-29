from pathlib import Path
from typing import Optional
import os
import yaml

WHISPER_MODEL_SIZE = os.getenv("WHISPER_MODEL_SIZE", "small")
WHISPER_DEVICE = os.getenv("WHISPER_DEVICE", "cpu")
WHISPER_COMPUTE_TYPE = os.getenv("WHISPER_COMPUTE_TYPE", "int8")

AUDIO_SAMPLE_RATE = 16000
AUDIO_CHANNELS = 1

BEAM_SIZE = 5
LANGUAGE = None

VAD_FILTER = False
VAD_FILTER_MIN_SILENCE_DURATION_MS = 500

WORD_TIMESTAMPS = False

BATCH_SIZE = 16

OUTPUT_DIR = Path.cwd()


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

# Faster Whisper Easy

A simple and powerful CLI for faster-whisper transcription with support for audio recording, multiple output formats, and VAD filtering.

## Features

- **Easy Recording**: Record audio from your microphone and transcribe it
- **Multiple Output Formats**: Support for plain text, JSON, SRT, and VTT formats
- **VAD Filtering**: Automatic silence removal using Silero VAD
- **Word Timestamps**: Get precise word-level timestamps for subtitles
- **Configuration Files**: YAML-based configuration for easy customization
- **Multiple Models**: Support for all Whisper model sizes including distil-whisper variants

## Installation

```bash
pip install -r requirements.txt
```

Or install in development mode:

```bash
pip install -e .
```

## Quick Start

### Transcribe an audio file

```bash
python -m src.cli transcribe audio.mp3
python -m src.cli transcribe audio.wav --model small --language en --output text
```

### Record and transcribe

```bash
python -m src.cli record
```

### Get help

```bash
python -m src.cli --help
python -m src.cli transcribe --help
python -m src.cli record --help
```

## Commands

### transcribe

Transcribe an audio file.

```bash
python -m src.cli transcribe AUDIO_FILE [OPTIONS]
```

Options:
- `-m, --model`: Whisper model size (default: small)
- `-d, --device`: Device to use (cpu or cuda)
- `-t, --compute-type`: Compute type (int8, float16, etc.)
- `-l, --language`: Language code (e.g., en, it, es)
- `-b, --beam-size`: Beam size for decoding (default: 5)
- `--vad/--no-vad`: Enable VAD filter
- `--word-timestamps/--no-word-timestamps`: Include word-level timestamps
- `-o, --output`: Output file path
- `--format`: Output format (text, json, srt, vtt)

### record

Record audio from microphone and transcribe.

```bash
python -m src.cli record [OPTIONS]
```

Options:
- `-m, --model`: Whisper model size
- `-d, --device`: Device to use
- `-t, --compute-type`: Compute type
- `-l, --language`: Language code
- `--duration`: Recording duration in seconds (optional)
- `-o, --output`: Output audio file path
- `--format`: Transcription output format

### models

List all supported Whisper models.

```bash
python -m src.cli models
```

### devices

List available audio devices.

```bash
python -m src.cli devices
```

### info

Show current configuration and model info.

```bash
python -m src.cli info
```

## Configuration File

Create a `config.yaml` file to customize defaults:

```yaml
model_size: small
device: cpu
compute_type: int8
beam_size: 5
language: en
vad_filter: false
vad_min_silence_ms: 500
word_timestamps: false
batch_size: 16
output_dir: ./output
```

Use it with:

```bash
python -m src.cli transcribe audio.mp3 -c config.yaml
```

## Supported Models

| Model | Size | Description |
|-------|------|-------------|
| tiny | ~39 MB | Smallest, fastest |
| base | ~74 MB | Small model |
| small | ~244 MB | Medium model |
| medium | ~769 MB | Large model |
| large | ~1550 MB | Largest model |
| turbo | ~310 MB | Optimized model |
| distil-large-v3 | ~900 MB | Distilled large |
| distil-medium.en | ~390 MB | Distilled medium (English) |

## Requirements

- Python 3.9+
- faster-whisper
- click
- sounddevice
- numpy
- PyYAML
- tqdm

## License

MIT

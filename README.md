# Faster Whisper Easy

A simple and powerful CLI for faster-whisper transcription with support for audio recording, multiple output formats, and VAD filtering.

## Features

- **Easy Recording**: Record audio from your microphone and transcribe it
- **Multiple Output Formats**: Support for plain text, JSON, SRT, and VTT formats
- **VAD Filtering**: Automatic silence removal using Silero VAD
- **Word Timestamps**: Get precise word-level timestamps for subtitles
- **Configuration Files**: YAML-based configuration for easy customization
- **Multiple Models**: Support for all Whisper model sizes including distil-whisper variants
- **Short Command**: Simple `fwe` command for quick access

## Installation

### Using uv (Recommended)

```bash
# Clone or navigate to the project
cd faster-whisper-easy

# Create virtual environment and install dependencies
uv venv
source .venv/bin/activate
uv pip install -e .
```

### Configuration

The project uses `config.yaml` in the current working directory for configuration. This allows different projects to have different default settings.

Use `fwe models set` to update the default model:

```bash
fwe models set small     # Set default model to small
fwe models set medium    # Set default model to medium
fwe models set turbo     # Set default model to turbo
fwe models list          # List all available models
```

Use `fwe languages set` to update the default language:

```bash
fwe languages set it     # Set default language to Italian
fwe languages set en     # Set default language to English
fwe languages set auto   # Set to auto-detect language
fwe languages list       # List all supported languages
```

### Using pip (Alternative)

```bash
pip install -r requirements.txt
pip install -e .
```

## Quick Start

### Using the `fwe` command

```bash
fwe --help           # Show all commands
fwe transcribe audio.mp3
fwe record           # Record and transcribe
fwe models list      # List available models
fwe models set small # Set default model
fwe languages set it # Set default language to Italian
fwe info             # Show current configuration
```

### Using python -m src.cli

```bash
python -m src.cli transcribe audio.mp3
python -m src.cli transcribe audio.wav --model small --language en
python -m src.cli record
```

## Commands

### transcribe

Transcribe an audio file.

```bash
fwe transcribe AUDIO_FILE [OPTIONS]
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

Examples:
```bash
fwe transcribe audio.mp3
fwe transcribe audio.wav --model small --language en
fwe transcribe audio.mp3 --format json --output result.json
fwe transcribe audio.mp3 --vad --word-timestamps
```

### record

Record audio from microphone and transcribe.

```bash
fwe record [OPTIONS]
```

Options:
- `-m, --model`: Whisper model size
- `-d, --device`: Device to use
- `-t, --compute-type`: Compute type
- `-l, --language`: Language code
- `--duration`: Recording duration in seconds (optional)
- `-o, --output`: Output audio file path
- `--format`: Transcription output format
- `--audio-device`: Audio input device index
- `--sample-rate`: Sample rate in Hz (auto-detected if not specified)

Examples:
```bash
fwe record
fwe record --model tiny --language en
fwe record --duration 30 --output recording.wav
fwe record --audio-device 0 --sample-rate 44100
```

### models

Manage Whisper models (list, set, get).

```bash
fwe models list    # List all supported models
fwe models set <model>  # Set the default model
fwe models get     # Show current default model
```

#### models list

List all supported Whisper models with their sizes and descriptions.

```bash
fwe models list
```

Shows all available models with a `*` marker next to the current default.

#### models set

Set the default Whisper model. Saves to `config.yaml` in the current project directory.

```bash
fwe models set small
fwe models set medium
fwe models set turbo
```

Examples:
```bash
# Set default to small
fwe models set small

# Set default to turbo (fast and accurate)
fwe models set turbo

# Verify the change
fwe info
```

Note: After changing the default model, you may need to restart your terminal or run:
```bash
source ~/.bashrc  # or ~/.zshrc
```

#### models get

Show the current default model.

```bash
fwe models get
```

### languages

Manage the default language for transcription.

```bash
fwe languages list    # List all supported languages
fwe languages set it  # Set default language to Italian
fwe languages set en  # Set default language to English
fwe languages set auto  # Set to auto-detect language
fwe languages get     # Show current default language
```

#### languages list

List all supported languages with their codes and descriptions.

```bash
fwe languages list
```

Shows all available languages with a `*` marker next to the current default.

#### languages set

Set the default language. Saves to `config.yaml` in the current project directory.

```bash
fwe languages set it     # Set default to Italian
fwe languages set en     # Set default to English
fwe languages set auto   # Set to auto-detect
```

Examples:
```bash
# Set default language to English
fwe languages set en

# Set to auto-detect language
fwe languages set auto

# Verify the change
fwe languages get
```

Available languages:
| Code | Language |
|------|----------|
| auto | Auto-detect |
| it | Italian |
| en | English |
| es | Spanish |
| fr | French |
| de | German |
| pt | Portuguese |

#### languages get

Show the current default language.

```bash
fwe languages get
```

### devices

List available audio devices with their supported sample rates.

```bash
fwe devices
```

Use the device index and sample rate with the record command:
```bash
fwe record --audio-device 0 --sample-rate 44100
```

### info

Show current configuration and model info.

```bash
fwe info
```

## Configuration File

The project uses `config.yaml` for configuration. The file is located in the current working directory (per-project).

### Default Configuration

```yaml
model_size: small
device: cpu
compute_type: int8
beam_size: 5
language: it
vad_filter: false
vad_min_silence_ms: 500
word_timestamps: false
batch_size: 16
output_dir: ./output
```

### Setting the Default Model

Use the `fwe models set` command to change the default model:

```bash
fwe models set small
```

This updates `config.yaml` automatically. The config file takes priority over environment variables.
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

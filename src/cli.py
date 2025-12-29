import click
from pathlib import Path
from datetime import datetime
import sys

from config import (
    load_config,
    apply_config,
    WHISPER_MODEL_SIZE,
    WHISPER_DEVICE,
    WHISPER_COMPUTE_TYPE,
    LANGUAGE,
    update_config_file,
    is_valid_model,
    get_supported_models,
    is_valid_language,
    get_supported_languages,
)
from whisper_service import WhisperService
from audio_recorder import AudioRecorder
from utils import format_duration, validate_audio_file, estimate_transcription_time


@click.group()
@click.option(
    "--config", "-c", type=click.Path(exists=True), help="Path to YAML config file"
)
@click.option("--verbose", "-v", is_flag=True, help="Enable verbose output")
@click.pass_context
def cli(ctx, config, verbose):
    if config:
        cfg = load_config(Path(config))
        apply_config(cfg)

    ctx.ensure_object(dict)
    ctx.obj["verbose"] = verbose


@cli.command()
@click.argument("audio_file", type=click.Path(exists=True))
@click.option("--model", "-m", default=WHISPER_MODEL_SIZE, help="Whisper model size")
@click.option(
    "--device", "-d", default=WHISPER_DEVICE, help="Device to use (cpu, cuda)"
)
@click.option(
    "--compute-type",
    "-t",
    default=WHISPER_COMPUTE_TYPE,
    help="Compute type (int8, float16, etc.)",
)
@click.option(
    "--language", "-l", default=LANGUAGE, help="Language code (e.g., en, it, es)"
)
@click.option("--beam-size", "-b", default=5, help="Beam size for decoding")
@click.option("--vad/--no-vad", default=False, help="Enable VAD filter")
@click.option(
    "--word-timestamps/--no-word-timestamps",
    default=False,
    help="Include word-level timestamps",
)
@click.option("--output", "-o", type=click.Path(), help="Output file path")
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["text", "json", "srt", "vtt"]),
    default="text",
    help="Output format",
)
@click.pass_context
def transcribe(
    ctx,
    audio_file,
    model,
    device,
    compute_type,
    language,
    beam_size,
    vad,
    word_timestamps,
    output,
    output_format,
):
    audio_path = Path(audio_file)

    if not validate_audio_file(audio_path):
        click.echo(f"Error: Invalid audio file: {audio_file}", err=True)
        sys.exit(1)

    click.echo(f"Transcribing: {audio_path}")
    click.echo(f"Model: {model} | Device: {device} | Compute: {compute_type}")

    try:
        whisper = WhisperService(
            model_size=model, device=device, compute_type=compute_type
        )
    except Exception as e:
        click.echo(f"Error loading model: {e}", err=True)
        sys.exit(1)

    output_path = Path(output) if output else None

    try:
        if output_format == "text":
            text = whisper.transcribe_to_text(
                audio_path,
                language=language,
                beam_size=beam_size,
                vad_filter=vad,
                word_timestamps=word_timestamps,
            )
            click.echo("\n=== Transcription ===")
            click.echo(text)

            if output_path:
                output_path.write_text(text, encoding="utf-8")
                click.echo(f"\nSaved to: {output_path}")

        elif output_format == "json":
            result = whisper.transcribe_to_json(
                audio_path,
                output_path=output_path,
                language=language,
                beam_size=beam_size,
                vad_filter=vad,
                word_timestamps=word_timestamps,
            )
            click.echo("\n=== Transcription (JSON) ===")
            import json

            click.echo(json.dumps(result, indent=2, ensure_ascii=False))

        elif output_format == "srt":
            srt = whisper.transcribe_to_srt(
                audio_path,
                output_path=output_path,
                language=language,
                beam_size=beam_size,
                vad_filter=vad,
            )
            click.echo("\n=== Transcription (SRT) ===")
            click.echo(srt)

        elif output_format == "vtt":
            vtt = whisper.transcribe_to_vtt(
                audio_path,
                output_path=output_path,
                language=language,
                beam_size=beam_size,
                vad_filter=vad,
            )
            click.echo("\n=== Transcription (VTT) ===")
            click.echo(vtt)

    except Exception as e:
        click.echo(f"Error during transcription: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.option("--model", "-m", default=WHISPER_MODEL_SIZE, help="Whisper model size")
@click.option(
    "--device", "-d", default=WHISPER_DEVICE, help="Device to use (cpu, cuda)"
)
@click.option("--compute-type", "-t", default=WHISPER_COMPUTE_TYPE, help="Compute type")
@click.option("--language", "-l", default=LANGUAGE, help="Language code")
@click.option("--duration", type=float, help="Recording duration in seconds (optional)")
@click.option("--output", "-o", type=click.Path(), help="Output audio file path")
@click.option(
    "--format",
    "output_format",
    type=click.Choice(["text", "json", "srt", "vtt"]),
    default="text",
    help="Transcription output format",
)
@click.option(
    "--audio-device",
    type=int,
    default=None,
    help="Audio input device index (use 'fwe devices' to list devices)",
)
@click.option(
    "--sample-rate",
    type=int,
    default=None,
    help="Sample rate in Hz (auto-detected if not specified)",
)
@click.pass_context
def record(
    ctx,
    model,
    device,
    compute_type,
    language,
    duration,
    output,
    output_format,
    audio_device,
    sample_rate,
):
    click.echo("=== Audio Recording ===")

    try:
        from audio_recorder import get_default_input_device, get_audio_devices

        if audio_device is None:
            audio_device = get_default_input_device()

        if sample_rate is None:
            click.echo(f"Using default audio device (index: {audio_device})")
            click.echo("Sample rate will be auto-detected for best performance.")
        else:
            click.echo(f"Using sample rate: {sample_rate} Hz")

        click.echo("Press ENTER to start recording...")
        input()

        recorder = AudioRecorder(sample_rate=sample_rate, device=audio_device)

        if sample_rate is None:
            click.echo(f"Auto-detected sample rate: {recorder.sample_rate} Hz")

        audio_buffer = recorder.record(duration=duration)

        if not audio_buffer:
            click.echo("No audio recorded!", err=True)
            sys.exit(1)

        if output:
            audio_path = Path(output)
            audio_path.write_bytes(audio_buffer.getvalue())
            click.echo(f"Audio saved to: {audio_path}")
        else:
            audio_path = audio_buffer

        click.echo("\nTranscribing recorded audio...")

        whisper = WhisperService(
            model_size=model, device=device, compute_type=compute_type
        )

        if output_format == "text":
            text = whisper.transcribe_to_text(audio_buffer, language=language)
            click.echo("\n=== Transcription ===")
            click.echo(text)

        elif output_format == "json":
            result = whisper.transcribe_to_json(audio_buffer, language=language)
            click.echo("\n=== Transcription (JSON) ===")
            import json

            click.echo(json.dumps(result, indent=2, ensure_ascii=False))

        elif output_format == "srt":
            srt = whisper.transcribe_to_srt(audio_buffer, language=language)
            click.echo("\n=== Transcription (SRT) ===")
            click.echo(srt)

        elif output_format == "vtt":
            vtt = whisper.transcribe_to_vtt(audio_buffer, language=language)
            click.echo("\n=== Transcription (VTT) ===")
            click.echo(vtt)

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.group()
def models():
    """Manage Whisper models"""
    pass


@models.command(name="list")
@click.pass_context
def models_list(ctx):
    """List all supported Whisper models"""
    click.echo("=== Supported Whisper Models ===")
    models = [
        ("tiny", "Smallest, fastest model (~39 MB)"),
        ("tiny.en", "English-only tiny model"),
        ("base", "Small model (~74 MB)"),
        ("base.en", "English-only base model"),
        ("small", "Medium model (~244 MB)"),
        ("small.en", "English-only small model"),
        ("medium", "Large model (~769 MB)"),
        ("medium.en", "English-only medium model"),
        ("large", "Largest model (~1550 MB)"),
        ("large-v1", "Whisper v1 large"),
        ("large-v2", "Whisper v2 large"),
        ("large-v3", "Whisper v3 large"),
        ("turbo", "Optimized small model (~310 MB)"),
        ("distil-large-v3", "Distil Whisper large v3"),
        ("distil-medium.en", "Distilled medium English"),
        ("distil-small.en", "Distilled small English"),
    ]

    current_model = WHISPER_MODEL_SIZE
    for model, desc in models:
        marker = "*" if model == current_model else " "
        click.echo(f"  {marker} {model:20s} - {desc}")

    click.echo(f"\nCurrent default: {current_model}")
    click.echo("Use 'fwe models set <model>' to change default")


@models.command(name="set")
@click.argument("model_name")
@click.pass_context
def models_set(ctx, model_name):
    """Set the default Whisper model"""
    if not is_valid_model(model_name):
        click.echo(f"Error: Invalid model '{model_name}'", err=True)
        click.echo("\nValid models:")
        for model in get_supported_models():
            click.echo(f"  - {model}")
        sys.exit(1)

    config_path = update_config_file("model_size", model_name)

    click.echo(f"✓ Default model set to: {model_name}")
    click.echo(f"\nConfiguration saved to: {config_path}")
    click.echo("\nTo use the new default, restart your terminal or run:")
    click.echo(f"  source ~/.bashrc  # or ~/.zshrc")


@models.command(name="get")
@click.pass_context
def models_get(ctx):
    """Show the current default model"""
    click.echo(f"Current default model: {WHISPER_MODEL_SIZE}")


@cli.command()
@click.pass_context
def devices(ctx):
    click.echo("=== Audio Devices ===")
    try:
        from audio_recorder import get_audio_devices, AudioRecorder

        devices = get_audio_devices()

        if not devices["input"]:
            click.echo("No input devices found!")
            return

        click.echo("\nInput Devices:")
        for i, device in enumerate(devices["input"]):
            name = device.get("name", "Unknown")
            channels = device.get("max_input_channels", 0)
            default_sr = device.get("default_samplerate", "Unknown")

            click.echo(f"  [{device['index']}] {name}")
            click.echo(f"      Channels: {channels}")
            click.echo(f"      Default Sample Rate: {default_sr} Hz")

            if device["index"] is not None:
                try:
                    recorder = AudioRecorder(device=device["index"])
                    supported_rates = recorder.get_supported_sample_rates(
                        device["index"]
                    )
                    if supported_rates:
                        click.echo(
                            f"      Supported Rates: {', '.join(map(str, supported_rates))} Hz"
                        )
                except:
                    pass

        if devices["output"]:
            click.echo("\nOutput Devices:")
            for i, device in enumerate(devices["output"]):
                click.echo(f"  [{device['index']}] {device.get('name', 'Unknown')}")

        click.echo("\nUse: fwe record --audio-device <index> --sample-rate <rate>")

    except Exception as e:
        click.echo(f"Error getting devices: {e}", err=True)


@cli.command()
@click.pass_context
def info(ctx):
    click.echo("=== Faster Whisper Easy ===")
    click.echo(f"Default Model: {WHISPER_MODEL_SIZE}")
    click.echo(f"Default Device: {WHISPER_DEVICE}")
    click.echo(f"Default Compute Type: {WHISPER_COMPUTE_TYPE}")
    click.echo(f"Default Language: {LANGUAGE}")

    try:
        whisper = WhisperService()
        models = whisper.get_supported_models()
        compute_types = whisper.get_supported_compute_types(WHISPER_DEVICE)

        click.echo(f"\nSupported Models: {len(models)}")
        click.echo(f"Supported Compute Types for {WHISPER_DEVICE}: {compute_types}")
        click.echo("\nUse 'fwe models' to manage models")
        click.echo("Use 'fwe languages' to manage default language")

    except Exception as e:
        click.echo(f"Note: Could not load model info ({e})")


@cli.group()
def languages():
    """Manage default language"""
    pass


@languages.command(name="list")
@click.pass_context
def languages_list(ctx):
    """List all supported languages"""
    click.echo("=== Supported Languages ===")

    current_lang = LANGUAGE
    for code, name in get_supported_languages():
        marker = "*" if code == current_lang else " "
        click.echo(f"  {marker} {code:10s} - {name}")

    click.echo(f"\nCurrent default: {current_lang}")
    click.echo("Use 'fwe languages set <code>' to change default")


@languages.command(name="set")
@click.argument("language_code")
@click.pass_context
def languages_set(ctx, language_code):
    """Set the default language"""
    if not is_valid_language(language_code):
        click.echo(f"Error: Invalid language code '{language_code}'", err=True)
        click.echo("\nValid languages:")
        for code, name in get_supported_languages():
            click.echo(f"  - {code:10s} ({name})")
        sys.exit(1)

    config_path = update_config_file("language", language_code)

    click.echo(f"✓ Default language set to: {language_code}")
    click.echo(f"\nConfiguration saved to: {config_path}")


@languages.command(name="get")
@click.pass_context
def languages_get(ctx):
    """Show the current default language"""
    click.echo(f"Current default language: {LANGUAGE}")


if __name__ == "__main__":
    cli()

import io
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional, Generator, Dict, Any, Union

sys.path.insert(0, str(Path(__file__).parent))

try:
    from faster_whisper import WhisperModel, BatchedInferencePipeline

    WHISPER_AVAILABLE = True
except ImportError:
    WHISPER_AVAILABLE = False

from config import (
    WHISPER_MODEL_SIZE,
    WHISPER_DEVICE,
    WHISPER_COMPUTE_TYPE,
    BEAM_SIZE,
    LANGUAGE,
    VAD_FILTER,
    VAD_FILTER_MIN_SILENCE_DURATION_MS,
    WORD_TIMESTAMPS,
    BATCH_SIZE,
    OUTPUT_DIR,
)


class WhisperService:
    def __init__(
        self,
        model_size: str = WHISPER_MODEL_SIZE,
        device: str = WHISPER_DEVICE,
        compute_type: str = WHISPER_COMPUTE_TYPE,
        device_index: int = 0,
        use_batched: bool = False,
    ):
        if not WHISPER_AVAILABLE:
            raise RuntimeError("Install dependencies: pip install faster-whisper")

        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type
        self.use_batched = use_batched

        print(f"Loading Whisper model ({model_size}) on {device}...")

        self.model = WhisperModel(
            model_size,
            device=device,
            compute_type=compute_type,
            device_index=device_index,
        )

        if use_batched:
            self.batched_model = BatchedInferencePipeline(model=self.model)
        else:
            self.batched_model = None

        print("Whisper model loaded!")

    def transcribe(
        self,
        audio_input: Union[str, Path, io.BytesIO],
        language: Optional[str] = LANGUAGE,
        beam_size: int = BEAM_SIZE,
        vad_filter: bool = VAD_FILTER,
        vad_parameters: Optional[Dict] = None,
        word_timestamps: bool = WORD_TIMESTAMPS,
        batch_size: int = BATCH_SIZE,
        progress: bool = True,
    ) -> Dict[str, Any]:
        if vad_filter and vad_parameters is None:
            vad_parameters = {
                "min_silence_duration_ms": VAD_FILTER_MIN_SILENCE_DURATION_MS
            }

        if self.batched_model:
            segments, info = self.batched_model.transcribe(
                audio_input,
                language=language,
                beam_size=beam_size,
                vad_filter=vad_filter,
                vad_parameters=vad_parameters,
                word_timestamps=word_timestamps,
                batch_size=batch_size,
            )
        else:
            segments, info = self.model.transcribe(
                audio_input,
                language=language,
                beam_size=beam_size,
                vad_filter=vad_filter,
                vad_parameters=vad_parameters,
                word_timestamps=word_timestamps,
            )

        print(f"Detected language: {info.language} ({info.language_probability:.2%})")

        result = {
            "language": info.language,
            "language_probability": info.language_probability,
            "segments": [],
        }

        for segment in segments:
            segment_data = {
                "start": segment.start,
                "end": segment.end,
                "text": segment.text.strip(),
            }

            if word_timestamps and hasattr(segment, "words") and segment.words:
                segment_data["words"] = [
                    {
                        "word": word.word,
                        "start": word.start,
                        "end": word.end,
                        "probability": word.probability,
                    }
                    for word in segment.words
                ]

            result["segments"].append(segment_data)

        return result

    def transcribe_to_text(
        self, audio_input: Union[str, Path, io.BytesIO], **kwargs
    ) -> str:
        result = self.transcribe(audio_input, **kwargs)

        full_text = " ".join(seg["text"] for seg in result["segments"])
        return full_text.strip()

    def transcribe_to_json(
        self,
        audio_input: Union[str, Path, io.BytesIO],
        output_path: Optional[Path] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        result = self.transcribe(audio_input, **kwargs)
        result["timestamp"] = datetime.now().isoformat()

        if output_path is None:
            output_path = (
                OUTPUT_DIR
                / f"transcription_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            )

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)

        print(f"JSON output saved to {output_path}")
        return result

    def transcribe_to_srt(
        self,
        audio_input: Union[str, Path, io.BytesIO],
        output_path: Optional[Path] = None,
        **kwargs,
    ) -> str:
        result = self.transcribe(audio_input, word_timestamps=True, **kwargs)

        if output_path is None:
            output_path = (
                OUTPUT_DIR
                / f"transcription_{datetime.now().strftime('%Y%m%d_%H%M%S')}.srt"
            )

        srt_lines = []
        for i, segment in enumerate(result["segments"], start=1):
            start_time = self._format_srt_time(segment["start"])
            end_time = self._format_srt_time(segment["end"])
            text = segment["text"]

            srt_lines.append(f"{i}")
            srt_lines.append(f"{start_time} --> {end_time}")
            srt_lines.append(text)
            srt_lines.append("")

        srt_content = "\n".join(srt_lines)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(srt_content)

        print(f"SRT output saved to {output_path}")
        return srt_content

    def _format_srt_time(self, seconds: float) -> str:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        ms = int((seconds % 1) * 1000)

        return f"{hours:02d}:{minutes:02d}:{secs:02d},{ms:03d}"

    def transcribe_to_vtt(
        self,
        audio_input: Union[str, Path, io.BytesIO],
        output_path: Optional[Path] = None,
        **kwargs,
    ) -> str:
        result = self.transcribe(audio_input, word_timestamps=True, **kwargs)

        if output_path is None:
            output_path = (
                OUTPUT_DIR
                / f"transcription_{datetime.now().strftime('%Y%m%d_%H%M%S')}.vtt"
            )

        vtt_lines = ["WEBVTT", ""]

        for segment in result["segments"]:
            start_time = self._format_vtt_time(segment["start"])
            end_time = self._format_vtt_time(segment["end"])
            text = segment["text"]

            vtt_lines.append(f"{start_time} --> {end_time}")
            vtt_lines.append(text)
            vtt_lines.append("")

        vtt_content = "\n".join(vtt_lines)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(vtt_content)

        print(f"VTT output saved to {output_path}")
        return vtt_content

    def _format_vtt_time(self, seconds: float) -> str:
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        ms = int((seconds % 1) * 1000)

        return f"{hours:02d}:{minutes:02d}:{secs:02d}.{ms:03d}"

    def get_supported_models(self) -> list:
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

    def get_supported_compute_types(self, device: str) -> list:
        if device == "cuda":
            return ["float16", "int8_float16", "int8"]
        else:
            return ["int8", "int8_float16", "float32"]

import io
import wave
import sys
import time
from typing import Optional, Callable, Union
from pathlib import Path

try:
    import sounddevice as sd  # type: ignore
    import numpy as np  # type: ignore

    AUDIO_AVAILABLE = True
except ImportError:
    AUDIO_AVAILABLE = False
    sd = None  # type: ignore
    np = None  # type: ignore

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from config import AUDIO_SAMPLE_RATE, AUDIO_CHANNELS


class AudioRecorder:
    def __init__(
        self,
        sample_rate: Optional[int] = None,
        channels: int = AUDIO_CHANNELS,
        device: Optional[int] = None,
        progress_callback: Optional[Callable] = None,
    ):
        if not AUDIO_AVAILABLE:
            raise RuntimeError("Install dependencies: pip install sounddevice numpy")

        self.channels = channels
        self.device = device
        self.progress_callback = progress_callback
        self.recording = []

        if sample_rate is None:
            self.sample_rate = self._detect_best_sample_rate(device)
        else:
            self.sample_rate = sample_rate

    def _detect_best_sample_rate(self, device: Optional[int] = None) -> int:
        if not AUDIO_AVAILABLE:
            return AUDIO_SAMPLE_RATE

        preferred_rates = [48000, 44100, 32000, 16000]

        for sr in preferred_rates:
            try:
                sd.check_input_settings(
                    device=device, channels=self.channels, samplerate=sr
                )
                return sr
            except:
                continue

        try:
            device_info = sd.query_devices(device, "input")
            default_sr = int(device_info["default_samplerate"])
            return default_sr if default_sr > 0 else 48000
        except:
            return 48000

    def get_supported_sample_rates(self, device: Optional[int] = None) -> list:
        if not AUDIO_AVAILABLE:
            return []

        supported = []
        for sr in [8000, 16000, 22050, 32000, 44100, 48000, 96000]:
            try:
                sd.check_input_settings(
                    device=device, channels=self.channels, samplerate=sr
                )
                supported.append(sr)
            except:
                continue
        return supported

    def record(self, duration: Optional[float] = None) -> Optional[io.BytesIO]:
        recording = []

        def callback(indata, frames, time_info, status):
            if status:
                print(status, file=sys.stderr)
            recording.append(indata.copy())
            if self.progress_callback:
                self.progress_callback(len(recording))

        print(f"Recording at {self.sample_rate} Hz... (Press ENTER to stop)")

        try:
            if duration:
                end_time = time.time() + duration
                with sd.InputStream(
                    samplerate=self.sample_rate,
                    channels=self.channels,
                    device=self.device,
                    callback=callback,
                ):
                    while time.time() < end_time:
                        sd.sleep(100)
            else:
                with sd.InputStream(
                    samplerate=self.sample_rate,
                    channels=self.channels,
                    device=self.device,
                    callback=callback,
                ):
                    input()
        except Exception as e:
            print(f"Error during recording: {e}", file=sys.stderr)
            return None

        if not recording:
            print("No audio recorded!")
            return None

        audio_array = np.concatenate(recording)
        audio_int16 = (audio_array * 32767).astype(np.int16)

        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(2)
            wf.setframerate(self.sample_rate)
            wf.writeframes(audio_int16.tobytes())

        buffer.seek(0)
        return buffer

    def record_to_file(
        self, output_path: Path, duration: Optional[float] = None
    ) -> bool:
        buffer = self.record(duration)
        if buffer:
            with open(output_path, "wb") as f:
                f.write(buffer.read())
            print(f"Audio saved to {output_path}")
            return True
        return False


def get_audio_devices():
    if not AUDIO_AVAILABLE:
        return {"input": [], "output": []}

    devices = sd.query_devices()
    input_devices = []
    for i, d in enumerate(devices):
        if d["max_input_channels"] > 0:
            d["index"] = i
            input_devices.append(d)

    output_devices = []
    for i, d in enumerate(devices):
        if d["max_output_channels"] > 0:
            d["index"] = i
            output_devices.append(d)

    return {"input": input_devices, "output": output_devices}


def get_default_input_device() -> Optional[int]:
    if not AUDIO_AVAILABLE:
        return None

    try:
        return sd.default.device[0]
    except:
        devices = get_audio_devices()
        if devices["input"]:
            return devices["input"][0].get("index")
        return None

import io
import wave
import sys
import time
from typing import Optional, Callable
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
        sample_rate: int = AUDIO_SAMPLE_RATE,
        channels: int = AUDIO_CHANNELS,
        progress_callback: Optional[Callable] = None,
    ):
        if not AUDIO_AVAILABLE:
            raise RuntimeError("Install dependencies: pip install sounddevice numpy")

        self.sample_rate = sample_rate
        self.channels = channels
        self.progress_callback = progress_callback
        self.recording = []

    def record(self, duration: Optional[float] = None) -> Optional[io.BytesIO]:
        recording = []

        def callback(indata, frames, time_info, status):
            if status:
                print(status, file=sys.stderr)
            recording.append(indata.copy())
            if self.progress_callback:
                self.progress_callback(len(recording))

        print("Recording... (Press ENTER to stop)")

        if duration:
            end_time = time.time() + duration
            with sd.InputStream(
                samplerate=self.sample_rate,  # type: ignore
                channels=self.channels,
                callback=callback,
            ):
                while time.time() < end_time:
                    sd.sleep(100)  # type: ignore
        else:
            with sd.InputStream(
                samplerate=self.sample_rate,  # type: ignore
                channels=self.channels,
                callback=callback,
            ):
                input()

        if not recording:
            print("No audio recorded!")
            return None

        audio_array = np.concatenate(recording)  # type: ignore
        audio_int16 = (audio_array * 32767).astype(np.int16)  # type: ignore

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

    devices = sd.query_devices()  # type: ignore
    input_devices = [d for d in devices if d["max_input_channels"] > 0]
    output_devices = [d for d in devices if d["max_output_channels"] > 0]

    return {"input": input_devices, "output": output_devices}

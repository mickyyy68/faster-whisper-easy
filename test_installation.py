#!/usr/bin/env python3
"""
Test script to verify faster-whisper-easy installation and basic functionality.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from whisper_service import WhisperService
from audio_recorder import AudioRecorder, get_audio_devices
from utils import format_duration, format_file_size


def test_whisper_service():
    print("=== Testing WhisperService ===")
    try:
        whisper = WhisperService(model_size="tiny", device="cpu", compute_type="int8")
        print(f"✓ WhisperService initialized successfully")
        print(f"✓ Supported models: {whisper.get_supported_models()[:5]}...")

        # Test transcription with a simple buffer
        import io
        import wave
        import numpy as np

        # Create test audio
        sample_rate = 16000
        duration = 0.5
        t = np.linspace(0, duration, int(sample_rate * duration), False)
        audio_data = 0.5 * np.sin(2 * np.pi * 440 * t)
        audio_int16 = (audio_data * 32767).astype(np.int16)

        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes(audio_int16.tobytes())
        buffer.seek(0)

        result = whisper.transcribe(buffer)
        print(
            f"✓ Transcription successful: '{result['segments'][0]['text'][:20] if result['segments'] else 'Empty'}'"
        )
        print(
            f"✓ Detected language: {result['language']} ({result['language_probability']:.1%})"
        )

        return True
    except Exception as e:
        print(f"✗ WhisperService test failed: {e}")
        return False


def test_audio_recorder():
    print("\n=== Testing AudioRecorder ===")
    try:
        devices = get_audio_devices()
        print(f"✓ Found {len(devices['input'])} input device(s)")
        if devices["input"]:
            print(f"  - {devices['input'][0]['name']}")

        print("✓ AudioRecorder module loaded successfully")
        return True
    except Exception as e:
        print(f"✗ AudioRecorder test failed: {e}")
        return False


def test_utils():
    print("\n=== Testing Utils ===")
    try:
        duration = format_duration(3661.5)
        print(f"✓ format_duration(3661.5s) = '{duration}'")

        size = format_file_size(1024 * 1024 * 5.5)
        print(f"✓ format_file_size(5.5MB) = '{size}'")

        return True
    except Exception as e:
        print(f"✗ Utils test failed: {e}")
        return False


def main():
    print("Faster-Whisper-Easy Test Suite")
    print("=" * 50)

    results = []
    results.append(("WhisperService", test_whisper_service()))
    results.append(("AudioRecorder", test_audio_recorder()))
    results.append(("Utils", test_utils()))

    print("\n" + "=" * 50)
    print("Test Results:")
    all_passed = True
    for name, passed in results:
        status = "✓ PASS" if passed else "✗ FAIL"
        print(f"  {name}: {status}")
        if not passed:
            all_passed = False

    print("=" * 50)
    if all_passed:
        print("All tests passed!")
        return 0
    else:
        print("Some tests failed!")
        return 1


if __name__ == "__main__":
    sys.exit(main())

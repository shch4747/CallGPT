import base64
import wave
import os

def decode_base64_audio(b64_string: str) -> bytes:
    """
    Convert base64 audio from Plivo to raw PCM bytes.
    """
    return base64.b64decode(b64_string)

def save_pcm_to_wav(pcm_bytes: bytes, filepath: str, channels=1, rate=16000, sampwidth=2):
    """
    Save raw PCM audio to a WAV file.
    """
    with wave.open(filepath, "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(sampwidth)
        wf.setframerate(rate)
        wf.writeframes(pcm_bytes)

def append_audio_chunk(buffer: bytearray, new_chunk: bytes):
    """
    Add a new chunk to an audio buffer (for GPT input or playback).
    """
    buffer.extend(new_chunk)
    return buffer

def normalize_audio(pcm_bytes: bytes) -> bytes:
    """
    Optional: normalize PCM audio levels.
    (You can implement actual normalization if needed)
    """
    # Placeholder: return as-is
    return pcm_bytes

def save_base64_audio_file(b64_string: str, filename: str, output_dir="out_audio"):
    """
    Save base64 audio as a WAV file.
    """
    os.makedirs(output_dir, exist_ok=True)
    pcm_bytes = decode_base64_audio(b64_string)
    filepath = os.path.join(output_dir, filename)
    save_pcm_to_wav(pcm_bytes, filepath)
    return filepath

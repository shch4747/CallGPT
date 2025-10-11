from flask import Blueprint, request
import asyncio
from gpt_client import connect_gpt, send_audio, commit_audio, receive_gpt_audio
from utils.audio_utils import decode_base64_audio
from plivo_client import play_audio

stream_bp = Blueprint("stream_bp", __name__)

# Keep track of active calls
calls = {}  # call_uuid -> dict with buffers and tasks

@stream_bp.route("/stream", methods=["POST"])
def plivo_stream():
    """
    This route receives live audio from Plivo during a call.
    """
    data = request.json

    # Extract call UUID
    call_uuid = None
    if "start" in data:
        call_uuid = data["start"].get("call_uuid")
    elif "media" in data:
        call_uuid = data["media"].get("call_uuid")

    if not call_uuid:
        return "Missing CallUUID", 400

    # Initialize call state if new
    if call_uuid not in calls:
        calls[call_uuid] = {}
        # Start GPT session asynchronously
        asyncio.create_task(init_gpt_session(call_uuid))

    # Handle audio chunk
    if "media" in data:
        audio_b64 = data["media"]["payload"]
        audio_bytes = decode_base64_audio(audio_b64)

        # Send audio to GPT
        asyncio.create_task(send_audio(call_uuid, audio_bytes))
        # Commit after each chunk (so GPT knows input is ready)
        asyncio.create_task(commit_audio(call_uuid))

    return "ok", 200


# --------------------------
# Async helpers for GPT
# --------------------------

async def init_gpt_session(call_uuid):
    """
    Connect to GPT Realtime and start receiving audio responses.
    """
    await connect_gpt(call_uuid)
    # Start task to listen for GPT's spoken responses
    asyncio.create_task(receive_gpt_audio(call_uuid, play_callback=play_gpt_audio))


async def play_gpt_audio(call_uuid, audio_bytes):
    """
    Play GPT's audio back to the caller via Plivo.
    """
    # Here you can either:
    # 1️⃣ Save as temporary WAV and provide URL to Plivo
    # 2️⃣ Stream directly if your Plivo account allows raw audio streaming

    # For simplicity, we save WAV and play via URL
    import os
    from config import OUTPUT_DIR, PUBLIC_BASE
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    filename = f"{call_uuid}.wav"
    filepath = os.path.join(OUTPUT_DIR, filename)

    # Save audio bytes to WAV file
    from utils.audio_utils import save_pcm_to_wav
    save_pcm_to_wav(audio_bytes, filepath)

    # Construct public URL for Plivo to play
    url = f"{PUBLIC_BASE}/static/{filename}"

    # Send audio to Plivo
    play_audio(call_uuid, url)

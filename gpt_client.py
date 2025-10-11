import asyncio
import json
import base64
import websockets
from config import GPT_REALTIME_WS, OPENAI_API_KEY

active_sessions = {}  # call_uuid -> ws

async def connect_gpt(call_uuid):
    """
    Open a WebSocket to GPT Realtime API and store it in active_sessions.
    """
    headers = [f"Authorization: Bearer {OPENAI_API_KEY}"]
    ws = await websockets.connect(GPT_REALTIME_WS, extra_headers=headers, max_size=None)
    active_sessions[call_uuid] = ws
    return ws

async def send_audio(call_uuid, audio_bytes):
    """
    Send audio chunk to GPT.
    """
    ws = active_sessions.get(call_uuid)
    if ws:
        payload = {
            "type": "input_audio_buffer.append",
            "audio": base64.b64encode(audio_bytes).decode("ascii")
        }
        await ws.send(json.dumps(payload))

async def commit_audio(call_uuid):
    """
    Signal GPT that user input is finished.
    """
    ws = active_sessions.get(call_uuid)
    if ws:
        await ws.send(json.dumps({"type": "input_audio_buffer.commit"}))

async def receive_gpt_audio(call_uuid, play_callback):
    """
    Receive GPT audio events and call 'play_callback' to play audio via Plivo.
    """
    ws = active_sessions.get(call_uuid)
    if ws is None:
        return

    buffer = bytearray()
    try:
        async for msg in ws:
            data = json.loads(msg)
            if data.get("type") == "output_audio.append":
                b64_audio = data.get("audio", "")
                buffer.extend(base64.b64decode(b64_audio))
            elif data.get("type") == "output_audio.commit":
                # Call the callback function to play audio
                await play_callback(call_uuid, bytes(buffer))
                buffer.clear()
    except websockets.ConnectionClosed:
        print(f"GPT WS closed for call {call_uuid}")
    finally:
        active_sessions.pop(call_uuid, None)

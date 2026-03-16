# CallGPT — LLM Access over Phone Calls

A real-time voice pipeline that makes GPT accessible via standard phone calls, targeting low-bandwidth and feature-phone environments. Built to explore LLM accessibility in rural and low-connectivity contexts where smartphones and internet access are unavailable.

## Architecture

```
Caller → Plivo (telephony) → Flask server → OpenAI Realtime API (WebSocket) → Plivo → Caller
```

1. An inbound call hits Plivo, which routes it to the Flask `/answer` endpoint
2. Flask returns XML instructing Plivo to begin streaming the caller's audio over WebSocket to `/stream`
3. Each audio chunk is decoded from base64 PCM, forwarded to the OpenAI Realtime API WebSocket, and committed for processing
4. GPT streams audio responses back; the server saves each response as a WAV file and instructs Plivo to play it into the active call

## Project Structure

```
CallGPT/
├── main.py              # Flask app entry point
├── config.py            # Environment variable loading (Plivo, OpenAI, public host)
├── gpt_client.py        # OpenAI Realtime API WebSocket session management
├── plivo_client.py      # Plivo REST client for audio playback into calls
├── routes/
│   ├── call_routes.py   # /answer — handles inbound call setup, returns Plivo XML
│   └── stream_routes.py # /stream — receives live audio chunks, drives GPT pipeline
└── utils/
    └── audio_utils.py   # PCM/WAV encoding, base64 decode, audio buffer utilities
```

## Key Components

**`gpt_client.py`** — manages per-call WebSocket sessions to the OpenAI Realtime API. Each call gets an independent session keyed by `call_uuid`. Audio is sent as base64-encoded PCM chunks via `input_audio_buffer.append` events, committed with `input_audio_buffer.commit`, and responses are received as streamed `output_audio.append` events.

**`stream_routes.py`** — stateful Flask route that tracks active calls, initializes GPT sessions asynchronously on first contact, and dispatches audio chunks to GPT in real time. On GPT response, saves PCM to WAV and triggers Plivo playback via a public URL.

**`audio_utils.py`** — handles the audio format pipeline: base64 decode from Plivo → raw PCM bytes → WAV file (16kHz, mono, 16-bit) for Plivo playback.

## Setup

```bash
pip install flask plivo openai websockets python-dotenv
```

Create a `.env` file:
```
PLIVO_AUTH_ID=your_plivo_auth_id
PLIVO_AUTH_TOKEN=your_plivo_auth_token
OPENAI_API_KEY=your_openai_api_key
GPT_REALTIME_WS=wss://api.openai.com/v1/realtime
PUBLIC_BASE=your-public-hostname.com
```

Run the server:
```bash
python main.py
```

Expose the server publicly (e.g. via ngrok) and configure your Plivo phone number to send inbound calls to `https://your-host/answer`.

## Status

Core pipeline is functional — inbound call handling, audio streaming to GPT, and response playback via Plivo are all implemented. Project was discontinued after we were unable to identify a viable customer segment for deployment.

## Tech

Python, Flask, WebSockets, Plivo API, OpenAI Realtime API, PCM/WAV audio processing

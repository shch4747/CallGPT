from flask import Blueprint, request, Response
from config import PUBLIC_BASE
from gpt_client import connect_gpt
import asyncio

call_bp = Blueprint("call_bp", __name__)

@call_bp.route("/answer", methods=["POST"])
def answer_call():
    """
    Handles incoming Plivo calls.
    Returns XML instructing Plivo to start streaming audio
    and gives a welcome message to the caller.
    """
    call_uuid = request.form.get("CallUUID")
    if not call_uuid:
        return "Missing CallUUID", 400

    # 1️⃣ Prepare the WebSocket streaming URL for Plivo
    stream_ws_url = f"wss://{PUBLIC_BASE}/stream"

    # 2️⃣ Optionally pre-initialize GPT session asynchronously
    # This ensures GPT is ready when the first audio chunk arrives
    asyncio.create_task(connect_gpt(call_uuid))

    # 3️⃣ Prepare XML response for Plivo
    xml = f"""
    <Response>
        <Start>
            <Stream url="{stream_ws_url}"/>
        </Start>
        <Speak>
            Welcome to the AI tutor. Please ask your question after the beep.
        </Speak>
    </Response>
    """

    # 4️⃣ Return XML with correct content type
    return Response(xml, mimetype="application/xml")

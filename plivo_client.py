from plivo import RestClient
from config import PLIVO_AUTH_ID, PLIVO_AUTH_TOKEN

client = RestClient(auth_id=PLIVO_AUTH_ID, auth_token=PLIVO_AUTH_TOKEN)

def play_audio(call_uuid: str, url: str):
    """
    Play an audio file into an active call.
    """
    try:
        res = client.calls.play(call_uuid, urls=[url])
        print("Plivo play response:", res)
    except Exception as e:
        print("Error playing audio via Plivo:", e)

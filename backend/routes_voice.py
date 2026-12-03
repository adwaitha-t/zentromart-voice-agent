"""Voice: wraps the same Gnani STT/TTS calls used in voice_agent_new.py."""
import os
import tempfile

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import Response

from .config import GNANI_API_KEY
from .schemas import SpeakRequest

router = APIRouter(prefix="/api/voice", tags=["voice"])

_clients = {}


def _client(kind: str):
    if not GNANI_API_KEY:
        raise HTTPException(503, "GNANI_API_KEY is not set in your .env file.")
    if kind not in _clients:
        try:
            if kind == "stt":
                from gnani.stt import GnaniSTTClient
                _clients[kind] = GnaniSTTClient(api_key=GNANI_API_KEY)
            else:
                from gnani.tts import GnaniTTSClient
                _clients[kind] = GnaniTTSClient(api_key=GNANI_API_KEY)
        except ImportError:
            raise HTTPException(
                503, "The Gnani Python package is not installed in this environment."
            )
    return _clients[kind]


@router.get("/status")
def status():
    try:
        import gnani  # noqa: F401
        installed = True
    except ImportError:
        installed = False
    return {"configured": bool(GNANI_API_KEY) and installed,
            "api_key_set": bool(GNANI_API_KEY), "sdk_installed": installed}


@router.post("/transcribe")
def transcribe(audio: UploadFile = File(...)):
    """Receives a 16 kHz mono WAV recorded in the browser, returns the text."""
    data = audio.file.read()
    if not data or len(data) > 10 * 1024 * 1024:
        raise HTTPException(400, "Audio is empty or larger than 10 MB.")
    client = _client("stt")
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
        tmp.write(data)
        path = tmp.name
    try:
        result = client.transcribe(path, language_code="en-IN")
    except Exception as exc:
        raise HTTPException(502, f"Gnani speech-to-text failed: {type(exc).__name__}")
    finally:
        os.unlink(path)
    return {"transcript": (result.get("transcript") or "").strip()}


@router.post("/speak")
def speak(body: SpeakRequest):
    client = _client("tts")
    try:
        audio = client.synthesize(
            body.text, voice="Kaveri", model="timbre-v2.5",
            language="en-IN", speed=1.0,
        )
    except Exception as exc:
        raise HTTPException(502, f"Gnani text-to-speech failed: {type(exc).__name__}")
    return Response(content=audio, media_type="audio/wav")

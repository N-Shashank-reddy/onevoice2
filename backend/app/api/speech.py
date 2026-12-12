from fastapi import APIRouter, File, Form, HTTPException, Response, UploadFile

from ..config import get_settings
from ..models.schemas import SynthesizeRequest
from ..speech.stt import NotConfigured, ProviderError, get_stt
from ..speech.tts import get_tts

router = APIRouter(prefix="/api/speech", tags=["speech"])
MAX_AUDIO_BYTES = 8 * 1024 * 1024


def _err(status, code, message):
    return HTTPException(status_code=status, detail={"code": code, "message": message})


@router.post("/transcribe")
async def transcribe(audio: UploadFile = File(...), language_hint: str = Form("te-en")):
    s, stt = get_settings(), get_stt()
    if not stt.configured(s):
        raise _err(503, "stt_not_configured", "Speech service not configured. You can type instead.")
    data = await audio.read()
    if not data or len(data) > MAX_AUDIO_BYTES:
        raise _err(400, "bad_audio", "Audio was empty or too large. Please try again.")
    try:
        text = stt.transcribe(data, audio.filename, audio.content_type, language_hint, s)
    except NotConfigured:
        raise _err(503, "stt_not_configured", "Speech service not configured. You can type instead.")
    except ProviderError as exc:
        raise _err(502, "stt_failed", f"{exc}. You can type instead.")
    return {"transcript": text, "provider": stt.name, "live": True}


@router.post("/synthesize")
def synthesize(req: SynthesizeRequest):
    s, tts = get_settings(), get_tts()
    if not tts.configured(s):
        raise _err(503, "tts_not_configured", "Speech service not configured.")
    try:
        wav = tts.synthesize(req.text, req.language, s)
    except NotConfigured:
        raise _err(503, "tts_not_configured", "Speech service not configured.")
    except ProviderError as exc:
        raise _err(502, "tts_failed", str(exc))
    return Response(content=wav, media_type="audio/wav")

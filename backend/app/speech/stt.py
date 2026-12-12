import httpx

from ..config import Settings
from ..models.schemas import SPEECH_CODES


class NotConfigured(Exception):
    pass


class ProviderError(Exception):
    pass


class SpeechToTextProvider:
    name = "base"

    def configured(self, s: Settings) -> bool:
        return False

    def transcribe(self, audio: bytes, filename: str, content_type: str, language_hint: str, s: Settings) -> str:
        raise NotImplementedError


class SarvamSTT(SpeechToTextProvider):
    """Sarvam AI speech-to-text. NOTE: written from public API docs; not exercised against the live API in this build."""
    name = "sarvam"
    URL = "https://api.sarvam.ai/speech-to-text"

    def configured(self, s):
        return bool(s.sarvam_api_key)

    def transcribe(self, audio, filename, content_type, language_hint, s):
        if not self.configured(s):
            raise NotConfigured("Speech service not configured")
        code = SPEECH_CODES.get(language_hint, "en-IN")
        try:
            r = httpx.post(self.URL, headers={"api-subscription-key": s.sarvam_api_key},
                           files={"file": (filename or "audio.webm", audio, content_type or "audio/webm")},
                           data={"model": s.sarvam_stt_model, "language_code": code}, timeout=30)
            r.raise_for_status()
            return (r.json().get("transcript") or "").strip()
        except Exception as exc:  # network/HTTP/JSON
            raise ProviderError(f"Speech recognition failed: {type(exc).__name__}") from exc


def get_stt() -> SpeechToTextProvider:
    return SarvamSTT()

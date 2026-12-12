import base64

import httpx

from ..config import Settings
from ..models.schemas import SPEECH_CODES
from .stt import NotConfigured, ProviderError


class TextToSpeechProvider:
    name = "base"

    def configured(self, s: Settings) -> bool:
        return False

    def synthesize(self, text: str, language: str, s: Settings) -> bytes:
        raise NotImplementedError


class SarvamTTS(TextToSpeechProvider):
    """Sarvam AI text-to-speech. NOTE: written from public API docs; not exercised against the live API in this build."""
    name = "sarvam"
    URL = "https://api.sarvam.ai/text-to-speech"

    def configured(self, s):
        return bool(s.sarvam_api_key)

    def synthesize(self, text, language, s):
        if not self.configured(s):
            raise NotConfigured("Speech service not configured")
        code = SPEECH_CODES.get(language, "en-IN")
        try:
            r = httpx.post(self.URL, headers={"api-subscription-key": s.sarvam_api_key},
                           json={"text": text, "target_language_code": code, "speaker": s.sarvam_tts_speaker,
                                 "model": s.sarvam_tts_model}, timeout=30)
            r.raise_for_status()
            return base64.b64decode(r.json()["audios"][0])
        except Exception as exc:
            raise ProviderError(f"Speech synthesis failed: {type(exc).__name__}") from exc


def get_tts() -> TextToSpeechProvider:
    return SarvamTTS()

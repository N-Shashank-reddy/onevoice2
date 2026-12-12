"""Environment-driven settings. Read on every call so tests can monkeypatch env."""
import os
from dataclasses import dataclass


def _flag(v: str) -> bool:
    return str(v).strip().lower() in {"1", "true", "yes"}


def _float(v, default: float) -> float:
    try:
        f = float(str(v).strip())
        return f if 0.2 <= f <= 20 else default
    except (TypeError, ValueError):
        return default


@dataclass(frozen=True)
class Settings:
    payment_mode: str
    upi_merchant_vpa: str
    upi_merchant_name: str
    upi_merchant_verified: bool
    sarvam_api_key: str
    sarvam_stt_model: str
    sarvam_tts_model: str
    sarvam_tts_speaker: str
    llm_provider: str  # none | anthropic | openai
    llm_api_key: str
    llm_model: str
    cors_origins: list
    # Optional per-service live data endpoints (see services/sources.py). Empty => bundled sample data.
    live_source_urls: dict
    live_source_timeout: float


def get_settings() -> Settings:
    e = os.environ.get
    llm_provider = (e("LLM_PROVIDER", "none") or "none").strip().lower()
    default_model = {"anthropic": "claude-sonnet-4-6", "openai": "gpt-4o-mini"}.get(llm_provider, "")
    return Settings(
        payment_mode=(e("PAYMENT_MODE", "demo") or "demo").strip().lower(),
        upi_merchant_vpa=(e("UPI_MERCHANT_VPA", "") or "").strip(),
        upi_merchant_name=(e("UPI_MERCHANT_NAME", "") or "").strip(),
        upi_merchant_verified=_flag(e("UPI_MERCHANT_VERIFIED", "false")),
        sarvam_api_key=(e("SARVAM_API_KEY", "") or "").strip(),
        sarvam_stt_model=e("SARVAM_STT_MODEL", "saarika:v2.5"),
        sarvam_tts_model=e("SARVAM_TTS_MODEL", "bulbul:v2"),
        sarvam_tts_speaker=e("SARVAM_TTS_SPEAKER", "anushka"),
        llm_provider=llm_provider,
        llm_api_key=(e("LLM_API_KEY", "") or "").strip(),
        llm_model=e("LLM_MODEL", default_model),
        cors_origins=[o.strip() for o in e("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000").split(",") if o.strip()],
        live_source_urls={
            "dth": (e("LIVE_DTH_PLANS_URL", "") or "").strip(),
            "mobile": (e("LIVE_MOBILE_PLANS_URL", "") or "").strip(),
            "movie": (e("LIVE_MOVIE_SHOWS_URL", "") or "").strip(),
            "bus": (e("LIVE_BUS_SEARCH_URL", "") or "").strip(),
        },
        live_source_timeout=_float(e("LIVE_SOURCE_TIMEOUT", "3.0"), 3.0),
    )

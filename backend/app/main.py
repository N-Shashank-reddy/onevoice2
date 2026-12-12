import os
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .api import conversation, payments, plans, speech
from .config import get_settings
from .payments.upi import effective_mode
from .speech.stt import get_stt
from .speech.tts import get_tts

app = FastAPI(title="OneVoice API", version="0.3.0")
app.add_middleware(CORSMiddleware, allow_origins=get_settings().cors_origins, allow_methods=["*"], allow_headers=["*"])
for r in (conversation.router, plans.router, speech.router, payments.router):
    app.include_router(r)


@app.get("/health")
def health():
    s = get_settings()
    mode, reason = effective_mode(s)
    llm_live = s.llm_provider in {"anthropic", "openai"} and bool(s.llm_api_key and s.llm_model)
    return {
        "status": "ok",
        "capabilities": {
            "stt": {"configured": get_stt().configured(s), "provider": get_stt().name},
            "tts": {"configured": get_tts().configured(s), "provider": get_tts().name},
            "llm": {"configured": llm_live, "provider": s.llm_provider if llm_live else "none",
                    "mode": "live" if llm_live else "deterministic-rules"},
            "payment": {"requested": s.payment_mode, "effective": mode, "reason": reason},
            "services": {k: {"data": "live" if (s.live_source_urls or {}).get(k) else "sample"}
                         for k in ("dth", "mobile", "movie", "bus")},
        },
        "data_notice": ("Sample/demo data for all four services unless a LIVE_*_URL is configured. "
                        "No real recharge, ticket or seat booking happens."),
    }


# Single-container hosting (e.g. Render): if STATIC_DIR points at the built frontend, serve it from the same origin.
# Mounted last, so /health and /api/* always win. Not set in docker-compose, where nginx serves the frontend.
_static = os.environ.get("STATIC_DIR", "")
if _static and Path(_static, "index.html").is_file():
    app.mount("/", StaticFiles(directory=_static, html=True), name="frontend")

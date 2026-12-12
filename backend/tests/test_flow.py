import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.payments.upi import build_upi_uri

c = TestClient(app)
ENV = ["PAYMENT_MODE", "UPI_MERCHANT_VPA", "UPI_MERCHANT_NAME", "UPI_MERCHANT_VERIFIED", "SARVAM_API_KEY",
       "LLM_PROVIDER", "LLM_API_KEY"]


@pytest.fixture(autouse=True)
def clean_env(monkeypatch):
    for k in ENV:
        monkeypatch.delenv(k, raising=False)


def say(text, sid=None, lang="te-en"):
    r = c.post("/api/conversation/message", json={"session_id": sid, "text": text, "language": lang})
    assert r.status_code == 200
    return r.json()


def to_confirmation():
    r = say("Naaku Sun Direct recharge cheyyali.")
    assert r["state"] == "COLLECTING_SUBSCRIBER" and "ఐడి" in r["reply"]  # Telugu script reply asking for the ID
    sid = r["session_id"]
    r = say("Demo account use cheyyi.", sid)
    assert r["state"] == "SHOWING_PLANS" and len(r["plans"]) == 4 and "₹250" in r["reply"] and "₹299" in r["reply"]
    assert {p["region"] for p in r["plans"]} == {"telugu"}
    r = say("299 rupees plan select cheyyi.", sid)
    assert r["state"] == "PLAN_SELECTED" and r["selected_plan_id"] == "SD299"
    r = say("Avunu, continue", sid)
    assert r["state"] == "AWAITING_CONFIRMATION" and r["summary"]["amount"] == 299
    return sid


def test_health_without_keys():
    h = c.get("/health").json()
    assert h["status"] == "ok"
    assert not h["capabilities"]["stt"]["configured"]
    assert h["capabilities"]["payment"]["effective"] == "demo"
    assert h["capabilities"]["llm"]["mode"] == "deterministic-rules"


def test_stt_tts_not_configured_is_explicit():
    r = c.post("/api/speech/transcribe", files={"audio": ("a.webm", b"123", "audio/webm")})
    assert r.status_code == 503 and "not configured" in r.json()["detail"]["message"]
    r = c.post("/api/speech/synthesize", json={"text": "hi"})
    assert r.status_code == 503


def test_full_demo_flow_and_labelling():
    sid = to_confirmation()
    r = say("Avunu", sid)
    assert r["state"] == "DEMO_PAYMENT" and r["confirmed"]
    p = c.post("/api/payments/prepare", json={"session_id": sid}).json()
    assert p["upi"]["available"] is False and "DEMO MODE" in p["summary"]["disclosure"]
    tid = p["transaction"]["transaction_id"]
    d = c.post("/api/payments/demo", json={"transaction_id": tid}).json()["transaction"]
    assert d["status"] == "DEMO_COMPLETE" and "no money was transferred" in d["status_label"]
    assert d["verified"] is False and d["recharge_executed"] is False
    assert c.post("/api/payments/demo", json={"transaction_id": tid}).status_code == 409


def test_missing_subscriber_asks_followup():
    r = say("Sun Direct recharge")
    assert r["state"] == "COLLECTING_SUBSCRIBER"
    r2 = say("SD-DEMO-9999", r["session_id"])
    assert "SD-DEMO-9999" in r2["reply"] and "దొరకలేదు" in r2["reply"] and r2["state"] == "COLLECTING_SUBSCRIBER"


def test_only_valid_plans_and_misheard_amount_recovery():
    r = say("Sun Direct recharge demo account")
    sid = r["session_id"]
    r = say("350 plan", sid)
    assert r["state"] == "SHOWING_PLANS" and r["selected_plan_id"] is None and "₹350" in r["reply"]
    r = say("first one", sid)
    assert r["selected_plan_id"] == "SD250"


def test_amount_correction_at_confirmation():
    sid = to_confirmation()
    r = say("no, 250 plan kavali", sid)
    assert r["state"] == "PLAN_SELECTED" and r["selected_plan_id"] == "SD250" and not r["confirmed"]


@pytest.mark.parametrize("utt", ["hmm", "yes 250 not 299", "maybe later", "Avunu kaadu"])
def test_ambiguous_confirmation_does_not_proceed(utt):
    sid = to_confirmation()
    r = say(utt, sid)
    assert r["state"] != "DEMO_PAYMENT" and not r["confirmed"]
    assert c.post("/api/payments/prepare", json={"session_id": sid}).status_code == 409


def test_prepare_requires_confirmation_but_accepts_button():
    sid = to_confirmation()
    assert c.post("/api/payments/prepare", json={"session_id": sid}).status_code == 409
    ok = c.post("/api/payments/prepare", json={"session_id": sid, "explicit_confirm": True})
    assert ok.status_code == 200 and ok.json()["transaction"]["amount"] == 299


def test_client_cannot_inject_amount():
    sid = to_confirmation()
    r = c.post("/api/payments/prepare", json={"session_id": sid, "explicit_confirm": True, "amount": 1})
    assert r.json()["transaction"]["amount"] == 299


def test_cancel_before_payment():
    sid = to_confirmation()
    r = say("cancel", sid)
    assert r["state"] == "IDLE" and "పేమెంట్ జరగలేదు" in r["reply"]
    assert c.post("/api/payments/prepare", json={"session_id": sid}).status_code == 409


def test_unsupported_provider_and_future_service():
    assert "సపోర్ట్ చేయడం లేదు" in say("Tata Play recharge cheyyali")["reply"]
    assert "భవిష్యత్తులో" in say("electricity bill pay cheyyali")["reply"]
    assert "ಮುಂದಿನ ದಿನಗಳಲ್ಲಿ" in say("electricity bill pay cheyyali", lang="kn-en")["reply"]


def test_upi_requires_valid_configuration(monkeypatch):
    monkeypatch.setenv("PAYMENT_MODE", "upi_intent")
    assert c.get("/health").json()["capabilities"]["payment"]["effective"] == "demo"
    sid = to_confirmation()
    p = c.post("/api/payments/prepare", json={"session_id": sid, "explicit_confirm": True}).json()
    assert p["upi"]["available"] is False


def test_upi_handoff_is_never_reported_as_success(monkeypatch):
    monkeypatch.setenv("PAYMENT_MODE", "upi_intent")
    monkeypatch.setenv("UPI_MERCHANT_VPA", "test.merchant@examplebank")  # placeholder for the test only
    monkeypatch.setenv("UPI_MERCHANT_NAME", "Test Merchant")
    monkeypatch.setenv("UPI_MERCHANT_VERIFIED", "true")
    sid = to_confirmation()
    r = say("Avunu", sid)
    assert r["state"] == "PAYMENT_HANDOFF"
    p = c.post("/api/payments/prepare", json={"session_id": sid}).json()
    assert p["upi"]["available"] and p["upi"]["uri"].startswith("upi://pay?pa=test.merchant%40examplebank")
    assert "am=299.00" in p["upi"]["uri"] and "cu=INR" in p["upi"]["uri"]
    tid = p["transaction"]["transaction_id"]
    h = c.post(f"/api/payments/{tid}/handoff").json()["transaction"]
    assert h["status"] == "PAYMENT_PENDING" and h["verified"] is False
    k = c.post(f"/api/payments/{tid}/check").json()["transaction"]
    assert k["status"] == "PAYMENT_NOT_VERIFIED" and "not verified" in k["status_label"]
    assert k["status"] != "PAYMENT_VERIFIED" and k["recharge_executed"] is False


def test_upi_uri_is_encoded():
    u = build_upi_uri("a@b", "Name & Co", 299, "x y&z=1")
    assert "&z=1" not in u and "Name%20%26%20Co" in u


def test_validate_selection_endpoint():
    ok = c.post("/api/dth/validate-selection", json={"provider": "Sun Direct", "plan_id": "SD299", "subscriber_ref": "sd demo 1001"})
    assert ok.json()["valid"]
    bad = c.post("/api/dth/validate-selection", json={"provider": "Dish TV", "plan_id": "XX", "subscriber_ref": "nope"})
    assert not bad.json()["valid"] and len(bad.json()["errors"]) == 3


def test_english_language_and_empty_input():
    r = say("I want a Sun Direct recharge", lang="en")
    assert "subscriber ID" in r["reply"] and "Sure" in r["reply"]
    assert "didn't hear" in say("   ", lang="en")["reply"]


# ---------------------------------------------------------------- v0.2.0: regional voice, Kannada, shopkeeper pitch
import re

from app.agent.numbers import number_words, parse_amount_words, speechify
from app.services import dth_recharge as dth
from app.services import pitch


def toks(s):
    return [t.lower() for t in re.findall(r"[A-Za-z0-9\u20B9\u0C00-\u0CFF]+", s)]


def test_number_words_telugu_and_kannada():
    assert number_words(299, "te-en") == "రెండు వందల తొంభై తొమ్మిది"
    assert number_words(250, "te-en") == "రెండు వందల యాభై"
    assert number_words(200, "te-en") == "రెండు వందలు" and number_words(100, "te-en") == "వంద"
    assert number_words(275, "kn-en") == "ಇನ್ನೂರ ಎಪ್ಪತ್ತೈದು"
    assert number_words(779, "kn-en") == "ಏಳುನೂರ ಎಪ್ಪತ್ತೊಂಬತ್ತು"
    assert number_words(46, "kn-en") == "ನಲವತ್ತಾರು"


def test_every_plan_number_round_trips_through_words():
    """What we say aloud for each price must parse back to the same price (TTS wording and STT parsing agree)."""
    for p in dth.list_plans():
        for lang in ("te-en", "kn-en"):
            assert parse_amount_words(toks(number_words(p["amount"], lang))) == p["amount"], (p["id"], lang)


def test_speechify_has_no_digits_for_te_kn():
    for lang in ("te-en", "kn-en"):
        out = speechify("₹299 plan, 90 days, account SD-DEMO-1001", lang)
        assert not re.search(r"\d|₹", out), out
    assert speechify("₹299 plan", "en") == "299 rupees plan"


def test_reply_includes_speech_with_spoken_amounts():
    sid = say("Naaku Sun Direct recharge cheyyali.")["session_id"]
    r = say("Demo account use cheyyi.", sid)
    assert "₹699" in r["reply"] and "ఆరు వందల తొంభై తొమ్మిది రూపాయలు" in r["speech"]
    assert not re.search(r"\d|₹", r["speech"])


def test_shopkeeper_pitch_is_built_from_plan_data():
    r = say("Sun Direct recharge demo account")
    text = r["reply"]
    v = dth.get_plan("SD699")
    assert "3 నెలల తెలుగు ప్యాక్" in text and "జెమిని టీవీ" in text and "₹699" in text   # value pack + its channels + price
    assert "హెచ్ డి" in text and "₹849" in text                                          # the HD alternative
    assert "₹51" in text and dth.saving_vs_monthly(v) == 51                                # saving is computed, not typed
    assert "శాంపిల్ డెమో" in text                                                         # still labelled sample data


def test_kannada_flow_end_to_end_in_kannada_script():
    r = say("ನನಗೆ ಸನ್ ಡೈರೆಕ್ಟ್ ರೀಚಾರ್ಜ್ ಮಾಡಬೇಕು", lang="kn-en")
    assert r["state"] == "COLLECTING_SUBSCRIBER" and "ಐಡಿ" in r["reply"]
    sid = r["session_id"]
    r = say("ಡೆಮೊ ಖಾತೆ ಬಳಸಿ", sid, "kn-en")
    assert r["state"] == "SHOWING_PLANS" and {p["region"] for p in r["plans"]} == {"kannada"}
    assert "ಉದಯ ಟಿವಿ" in r["reply"] and "₹779" in r["reply"]
    r = say("ಏಳುನೂರ ಎಪ್ಪತ್ತೊಂಬತ್ತು ಪ್ಲಾನ್", sid, "kn-en")          # spoken Kannada number words
    assert r["selected_plan_id"] == "SDK779"
    r = say("ಹೌದು", sid, "kn-en")
    assert r["state"] == "AWAITING_CONFIRMATION" and r["summary"]["amount"] == 779
    assert say("ಬೇಡ", sid, "kn-en")["state"] == "SHOWING_PLANS"
    assert say("ರದ್ದು", sid, "kn-en")["state"] == "IDLE"


def test_telugu_script_input_and_spoken_number_words():
    sid = say("నాకు సన్ డైరెక్ట్ రీఛార్జ్ చేయాలి")["session_id"]
    assert say("డెమో అకౌంట్ వాడండి", sid)["state"] == "SHOWING_PLANS"
    r = say("రెండు వందల యాభై ప్లాన్", sid)
    assert r["selected_plan_id"] == "SD250"
    assert say("అవును", sid)["state"] == "AWAITING_CONFIRMATION"


def test_months_and_hd_preferences_narrow_down_with_memory():
    sid = say("Sun Direct recharge demo account")["session_id"]
    r = say("3 nelalu pack kavali", sid)                       # 3 months -> regular or HD?
    assert r["state"] == "SHOWING_PLANS" and "₹699" in r["reply"] and "₹849" in r["reply"] and r["selected_plan_id"] is None
    r = say("HD", sid)                                         # remembers "3 months"
    assert r["selected_plan_id"] == "SD849"
    sid2 = say("Sun Direct recharge demo account")["session_id"]
    assert "నెల" in say("HD pack kavali", sid2)["reply"] and say("1 month", sid2)["selected_plan_id"] == "SD299"


def test_three_months_is_not_read_as_third_plan():
    sid = say("Sun Direct recharge demo account")["session_id"]
    assert say("మూడు నెలల హెచ్ డి", sid)["selected_plan_id"] == "SD849"   # not "third plan" (SD699)


def test_regions_do_not_mix():
    sid = say("Sun Direct recharge demo account", lang="kn-en")["session_id"]
    r = say("299 plan", sid, "kn-en")                                       # a Telugu-pack price
    assert r["selected_plan_id"] is None and "₹299" in r["reply"]
    sid = say("Sun Direct recharge demo account", lang="en")["session_id"]
    assert {p["region"] for p in say("hmm", sid, "en")["plans"]} == {"telugu"}          # English defaults to Telugu packs
    assert {p["region"] for p in say("kannada packs please", sid, "en")["plans"]} == {"kannada"}  # explicit mention switches
    assert {p["region"] for p in say("hmm", sid, "en")["plans"]} == {"kannada"}         # and it sticks


def test_suggestion_chips_only_offer_real_plans():
    for lang in ("te-en", "kn-en", "en"):
        sid = say("Sun Direct recharge demo account", lang=lang)["session_id"]
        r = say("hmm", sid, lang)
        amounts = {p["amount"] for p in r["plans"]}
        for chip in r["suggestions"]:
            assert any(str(a) in chip for a in amounts), (lang, chip)


def test_payment_prompts_point_to_top_of_screen_in_every_language():
    for lang, word, amt in (("te-en", "పైన", 299), ("kn-en", "ಮೇಲಿರುವ", 329), ("en", "top", 299)):
        sid = say("Sun Direct recharge demo account", lang=lang)["session_id"]
        say(f"{amt} plan", sid, lang)
        say("yes", sid, lang)
        assert word in say("yes", sid, lang)["reply"]


def test_speech_providers_get_the_right_language_code(monkeypatch):
    import app.speech.stt as stt_mod
    import app.speech.tts as tts_mod
    seen = []

    class R:
        def raise_for_status(self): pass
        def json(self): return {"transcript": "x", "audios": ["AAAA"]}

    monkeypatch.setattr(stt_mod.httpx, "post", lambda *a, **k: (seen.append(k), R())[1])
    monkeypatch.setattr(tts_mod.httpx, "post", lambda *a, **k: (seen.append(k), R())[1])
    monkeypatch.setenv("SARVAM_API_KEY", "test-key")
    from app.config import get_settings
    s = get_settings()
    for lang, code in (("te-en", "te-IN"), ("kn-en", "kn-IN"), ("en", "en-IN")):
        stt_mod.SarvamSTT().transcribe(b"1", "a.webm", "audio/webm", lang, s)
        tts_mod.SarvamTTS().synthesize("hi", lang, s)
        assert seen[-2]["data"]["language_code"] == code and seen[-1]["json"]["target_language_code"] == code


def test_long_pitch_fits_the_tts_request_limit():
    r = say("Sun Direct recharge demo account")
    assert len(r["speech"]) > 600                       # the old 600-char limit would have rejected this
    ok = c.post("/api/speech/synthesize", json={"text": r["speech"], "language": "te-en"})
    assert ok.status_code == 503                        # reaches the "not configured" check, i.e. passed validation


def test_single_container_serves_frontend_and_api(tmp_path, monkeypatch):
    """Render build: with STATIC_DIR set, '/' serves the app and /health + /api still reach the backend."""
    import importlib
    import app.main as main_mod
    (tmp_path / "index.html").write_text("<html><title>OneVoice</title></html>")
    monkeypatch.setenv("STATIC_DIR", str(tmp_path))
    m = importlib.reload(main_mod)
    try:
        cl = TestClient(m.app)
        assert "OneVoice" in cl.get("/").text
        assert cl.get("/health").json()["status"] == "ok"
        assert cl.post("/api/conversation/message", json={"text": "Sun Direct recharge", "language": "en"}).status_code == 200
    finally:
        monkeypatch.delenv("STATIC_DIR")
        importlib.reload(main_mod)

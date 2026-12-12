import { useCallback, useEffect, useRef, useState } from "react";

const MAX_MS = 15000;
const SR_LANG = { "te-en": "te-IN", "kn-en": "kn-IN", en: "en-IN" };
const SR = typeof window !== "undefined" ? window.SpeechRecognition || window.webkitSpeechRecognition : null;
export const browserRecognitionSupported = !!SR;

/**
 * Two honest modes:
 *  - "recorder": record audio and send it to the backend STT provider (Sarvam) via onAudio(blob).
 *                No words are available until the server answers, so the UI shows a live *level* meter.
 *  - "browser":  the browser's own SpeechRecognition (Chrome/Edge; sends audio to the browser vendor) via
 *                onText(text), with interim results so words appear on screen as they are spoken.
 *
 * Exposes `interim` (words heard so far, browser mode only) and `level` (0..1 microphone loudness) so the
 * screen can react while the person is still speaking.
 */
export function useVoiceInput({ onAudio, onText, mode, language }) {
  const [listening, setListening] = useState(false);
  const [error, setError] = useState(null);
  const [interim, setInterim] = useState("");
  const [level, setLevel] = useState(0);
  const rec = useRef(null);
  const chunks = useRef([]);
  const timer = useRef(null);
  const cancelled = useRef(false);
  const audioCtx = useRef(null);
  const raf = useRef(null);
  const meterStream = useRef(null);

  const stopMeter = useCallback(() => {
    cancelAnimationFrame(raf.current);
    raf.current = null;
    meterStream.current?.getTracks?.().forEach((t) => t.stop());
    meterStream.current = null;
    if (audioCtx.current) { audioCtx.current.close?.(); audioCtx.current = null; }
    setLevel(0);
  }, []);

  /** Mic loudness, for the animated ring/waveform. Purely cosmetic - never sent anywhere. */
  const startMeter = useCallback((stream) => {
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx || !stream) return;
    try {
      const ctx = new Ctx();
      audioCtx.current = ctx;
      const src = ctx.createMediaStreamSource(stream);
      const analyser = ctx.createAnalyser();
      analyser.fftSize = 512;
      src.connect(analyser);
      const buf = new Uint8Array(analyser.frequencyBinCount);
      const tick = () => {
        analyser.getByteTimeDomainData(buf);
        let peak = 0;
        for (let i = 0; i < buf.length; i += 1) peak = Math.max(peak, Math.abs(buf[i] - 128) / 128);
        setLevel((prev) => prev * 0.6 + Math.min(1, peak * 2.2) * 0.4);
        raf.current = requestAnimationFrame(tick);
      };
      tick();
    } catch {
      /* a level meter is optional - speech still works without it */
    }
  }, []);

  const cleanup = useCallback(() => {
    clearTimeout(timer.current);
    rec.current?.stream?.getTracks?.().forEach((t) => t.stop());
    rec.current = null;
    stopMeter();
    setListening(false);
    setInterim("");
  }, [stopMeter]);

  useEffect(() => () => cleanup(), [cleanup]);

  const startBrowser = () => {
    if (!SR) { setError("This browser has no built-in speech recognition. Use Chrome or Edge, or type instead."); return; }
    const r = new SR();
    r.lang = SR_LANG[language] || "en-IN";
    r.interimResults = true;   // show words as they arrive
    r.maxAlternatives = 1;
    r.continuous = false;
    let heard = "";
    cancelled.current = false;
    r.onresult = (e) => {
      let finalText = "";
      let live = "";
      for (let i = 0; i < e.results.length; i += 1) {
        const r0 = e.results[i][0].transcript;
        if (e.results[i].isFinal) finalText += r0; else live += r0;
      }
      if (finalText) heard = finalText;
      setInterim((finalText || "") + live);
    };
    r.onerror = (e) => {
      const msg = {
        "not-allowed": "Microphone permission was denied. Click the lock icon in the address bar, allow the microphone, then try again - or type instead.",
        "service-not-allowed": "Microphone or speech service is blocked in this browser. Type instead.",
        "no-speech": "I didn't hear anything. Tap the microphone and try again.",
        "audio-capture": "No microphone was found. Check your device, or type instead.",
        network: "Browser speech recognition needs an internet connection. Type instead.",
        "language-not-supported": "This browser can't recognise that language. Try English, or type.",
      }[e.error];
      if (msg && e.error !== "aborted") setError(msg);
    };
    r.onend = () => {
      const skip = cancelled.current;
      cleanup();
      if (!skip && heard.trim()) onText(heard.trim());
    };
    try {
      r.start();
      rec.current = r;
      setListening(true);
      setInterim("");
      // a separate stream just for the level meter (SpeechRecognition does not expose one)
      navigator.mediaDevices?.getUserMedia?.({ audio: true })
        .then((stream) => { if (rec.current) { meterStream.current = stream; startMeter(stream); } else stream.getTracks().forEach((t) => t.stop()); })
        .catch(() => {});
      timer.current = setTimeout(() => { try { r.stop(); } catch { /* already stopped */ } }, MAX_MS);
    } catch {
      setError("Couldn't start speech recognition. Please type instead.");
    }
  };

  const startRecorder = async () => {
    if (!navigator.mediaDevices?.getUserMedia || typeof MediaRecorder === "undefined") {
      setError("This browser can't record audio. Please type instead.");
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const r = new MediaRecorder(stream);
      chunks.current = [];
      cancelled.current = false;
      r.ondataavailable = (e) => e.data.size && chunks.current.push(e.data);
      r.onstop = () => {
        const blob = new Blob(chunks.current, { type: r.mimeType || "audio/webm" });
        const skip = cancelled.current;
        cleanup();
        if (!skip && blob.size > 0) onAudio(blob);
      };
      r.start();
      rec.current = r;
      setListening(true);
      startMeter(stream);
      timer.current = setTimeout(() => r.state === "recording" && r.stop(), MAX_MS);
    } catch (e) {
      setError(
        e?.name === "NotAllowedError" || e?.name === "SecurityError"
          ? "Microphone permission was denied. Allow microphone access in your browser, or type instead."
          : "Couldn't start the microphone. Please type instead."
      );
    }
  };

  const start = useCallback(() => {
    setError(null);
    return mode === "browser" ? startBrowser() : startRecorder();
  }, [mode, language, onAudio, onText]); // eslint-disable-line react-hooks/exhaustive-deps

  const stop = useCallback(() => {
    const r = rec.current;
    if (!r) return;
    if (mode === "browser") { try { r.stop(); } catch { /* ignore */ } }
    else if (r.state === "recording") r.stop();
  }, [mode]);

  const cancel = useCallback(() => {
    cancelled.current = true;
    const r = rec.current;
    if (!r) return cleanup();
    if (mode === "browser") { try { r.abort(); } catch { /* ignore */ } }
    else if (r.state === "recording") r.stop();
    else cleanup();
  }, [mode, cleanup]);

  return { listening, error, start, stop, cancel, interim, level };
}

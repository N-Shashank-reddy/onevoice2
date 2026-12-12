import { synthesize } from "./api.js";

let audio = null;
let token = 0; // bumped on every stop/new utterance so older playback loops quietly give up

const BROWSER_LANG = { "te-en": "te-IN", "kn-en": "kn-IN", en: "en-IN" };

export function stopSpeaking() {
  token += 1;
  if (audio) { audio.pause(); audio = null; }
  if ("speechSynthesis" in window) window.speechSynthesis.cancel();
}

/** Split long replies at sentence ends so the first sentence starts playing quickly and each request stays small. */
export function chunkText(text, max = 380) {
  const sentences = (text.match(/[^.?!।\n]+[.?!।]*/g) || []).map((s) => s.trim()).filter(Boolean); // no lookbehind: older Safari
  const out = [];
  let cur = "";
  for (const s of sentences) {
    if (cur && (cur + " " + s).length > max) { out.push(cur); cur = s; } else cur = cur ? cur + " " + s : s;
  }
  if (cur) out.push(cur);
  return out.length ? out : [text];
}

function playBlob(blob) {
  return new Promise((resolve, reject) => {
    const a = new Audio(URL.createObjectURL(blob));
    audio = a;
    a.onended = a.onpause = () => { URL.revokeObjectURL(a.src); resolve(); };
    a.onerror = () => reject(new Error("playback failed"));
    a.play().catch(reject);
  });
}

function pickVoice(lang) {
  const voices = window.speechSynthesis.getVoices?.() || [];
  return voices.find((v) => v.lang === lang) || voices.find((v) => v.lang?.startsWith(lang.slice(0, 2)));
}

/**
 * Speaks `text`. Resolves once playback has *started* (or is impossible) with which engine is speaking:
 * "provider" (Sarvam TTS), "browser" (built-in voice fallback) or "none". onEnd fires when all speech finishes.
 * `text` should be the backend's `speech` field (native script, amounts as words) so the voice sounds regional.
 */
export function speak(text, language, providerConfigured, onEnd) {
  stopSpeaking();
  const my = token;
  const parts = chunkText(text);
  return new Promise((resolve) => {
    let announced = false;
    const announce = (v) => { if (!announced) { announced = true; resolve(v); } };

    const viaBrowser = () => {
      if (!("speechSynthesis" in window)) { announce("none"); onEnd?.(); return; }
      const lang = BROWSER_LANG[language] || "en-IN";
      const voice = pickVoice(lang);
      announce("browser");
      const next = (i) => {
        if (my !== token) return;
        if (i >= parts.length) { onEnd?.(); return; }
        const u = new SpeechSynthesisUtterance(parts[i]);
        u.lang = lang;
        if (voice) u.voice = voice;
        u.onend = () => next(i + 1);
        u.onerror = () => { if (my === token) onEnd?.(); };
        window.speechSynthesis.speak(u);
      };
      next(0);
    };

    (async () => {
      if (!providerConfigured) return viaBrowser();
      try {
        let pending = synthesize(parts[0], language);
        for (let i = 0; i < parts.length; i += 1) {
          const blob = await pending;
          if (my !== token) return announce("none");
          pending = i + 1 < parts.length ? synthesize(parts[i + 1], language) : null; // fetch the next piece while this one plays
          if (pending) pending.catch(() => {});
          const done = playBlob(blob);
          announce("provider");
          await done;
          if (my !== token) return undefined;
        }
        onEnd?.();
      } catch {
        if (my !== token) return announce("none");
        viaBrowser(); // provider failed: fall back to the browser voice (never pretend it was Sarvam)
      }
      return undefined;
    })();
  });
}

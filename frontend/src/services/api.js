const BASE = import.meta.env.VITE_API_BASE || "";

async function req(path, opts) {
  let res;
  try {
    res = await fetch(BASE + path, opts);
  } catch {
    const e = new Error("Cannot reach the OneVoice server. Check that the backend is running.");
    e.code = "network";
    throw e;
  }
  if (!res.ok) {
    let d = null;
    try { d = await res.json(); } catch { /* ignore */ }
    const e = new Error(d?.detail?.message || (typeof d?.detail === "string" ? d.detail : `Request failed (${res.status})`));
    e.code = d?.detail?.code || `http_${res.status}`;
    throw e;
  }
  return res;
}
const json = (body) => ({ method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });

export const getHealth = async () => (await req("/health")).json();
export const getServices = async (language) =>
  (await req(`/api/services?language=${encodeURIComponent(language)}`)).json();
export const sendMessage = async (p) => (await req("/api/conversation/message", json(p))).json();
export const transcribe = async (blob, language_hint) => {
  const fd = new FormData();
  const ext = (blob.type || "").includes("mp4") ? "m4a" : (blob.type || "").includes("aac") ? "aac" : "webm";
  fd.append("audio", blob, `speech.${ext}`);
  fd.append("language_hint", language_hint);
  return (await req("/api/speech/transcribe", { method: "POST", body: fd })).json();
};
export const synthesize = async (text, language) => (await req("/api/speech/synthesize", json({ text, language }))).blob();
export const preparePayment = async (session_id, explicit_confirm) =>
  (await req("/api/payments/prepare", json({ session_id, explicit_confirm }))).json();
export const runDemoPayment = async (transaction_id) => (await req("/api/payments/demo", json({ transaction_id }))).json();
export const markHandoff = async (id) => (await req(`/api/payments/${id}/handoff`, { method: "POST" })).json();
export const checkPayment = async (id) => (await req(`/api/payments/${id}/check`, { method: "POST" })).json();

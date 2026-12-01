// Shared helpers for every AYUVERSE page.
const $ = (s, el = document) => el.querySelector(s);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
async function api(path, body) {
  const r = await fetch(path, body === undefined ? {} : {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(body)});
  const j = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(j.detail || r.statusText);
  return j;
}
function toast(t, ms = 3200) { const d = document.createElement("div"); d.className = "toast"; d.textContent = t; document.body.append(d); setTimeout(() => d.remove(), ms); }
function verseHTML(v, open = false) {
  if (!v || !v.cite) return "";
  return `<details class="vx" ${open ? "open" : ""}><summary>📜 Source: ${esc(v.cite)} · show the verse</summary>
  <div class="verse"><div class="cite">${esc(v.cite)}</div><div class="dev">${esc(v.devanagari)}</div><div class="iast">${esc(v.iast)}</div>
  ${v.gist ? `<div class="ink2" style="font-size:13px;margin-top:4px">Meaning: ${esc(v.gist)}</div>` : ""}</div></details>`;
}
// Read aloud (patient messages). Uses the phone's own voice; Hindi when available.
function speak(text, lang = "en") {
  if (!("speechSynthesis" in window)) return toast("Read-aloud is not supported on this phone");
  speechSynthesis.cancel();
  const u = new SpeechSynthesisUtterance(text); u.lang = lang === "hi" ? "hi-IN" : "en-IN"; u.rate = 0.95;
  speechSynthesis.speak(u);
}
function speakBtn(text, lang) { return `<button class="speak" data-say="${esc(text)}" data-lang="${lang}">🔊 Read aloud</button>`; }
document.addEventListener("click", e => { const b = e.target.closest("[data-say]"); if (b) speak(b.dataset.say, b.dataset.lang); });
function fmtTime(iso) { if (!iso) return ""; const d = new Date(iso); return d.toLocaleString([], {day: "numeric", month: "short", hour: "numeric", minute: "2-digit"}); }
function modal(html) {
  const m = document.createElement("div"); m.className = "modal"; m.innerHTML = `<div class="card">${html}<button class="btn block" style="margin-top:12px" data-close>Close</button></div>`;
  m.addEventListener("click", e => { if (e.target === m || e.target.closest("[data-close]")) m.remove(); }); document.body.append(m); return m;
}

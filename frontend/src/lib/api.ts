export async function api<T = any>(path: string, body?: unknown): Promise<T> {
  const r = await fetch(path, body === undefined ? {} : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) })
  const j = await r.json().catch(() => ({}))
  if (!r.ok) throw new Error(j.detail || r.statusText)
  return j as T
}
export const fmtTime = (iso?: string) => iso ? new Date(iso).toLocaleString([], { day: "numeric", month: "short", hour: "numeric", minute: "2-digit" }) : ""
export function speak(text: string, lang = "en") {
  if (!("speechSynthesis" in window)) return
  speechSynthesis.cancel()
  const u = new SpeechSynthesisUtterance(text.replace(/\[\d+\]/g, ""))
  u.lang = ({ hi: "hi-IN", mr: "mr-IN" } as Record<string, string>)[lang] || "en-IN"; u.rate = 0.95
  speechSynthesis.speak(u)
}

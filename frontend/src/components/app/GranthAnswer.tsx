import { HoverCard, HoverCardContent, HoverCardTrigger } from "@/components/ui/hover-card"
import { Badge } from "@/components/ui/badge"
import { ShieldAlert, ShieldCheck, Siren, CircleSlash } from "lucide-react"
import { VerseBody, Speak, type Verse } from "./bits"
import { cn } from "@/lib/utils"

export type Answer = { question: string; answer: string; mode: string; safety?: string | null; sources: Verse[]; checks: { name: string; result: string; detail?: string }[]; disclaimer: string; audit_id: string; ms: number }

export const MODE: Record<string, { label: string; tone: "ok" | "warn" | "danger" | "muted" }> = {
  model: { label: "AyurParam · citations checked", tone: "ok" },
  retrieval_only: { label: "Verse summaries · model offline", tone: "ok" },
  retrieval_only_citation_failed: { label: "Verse summaries · model failed citation check", tone: "warn" },
  retrieval_only_model_declined: { label: "Verse summaries · model said not in sources", tone: "warn" },
  abstain: { label: "Not in the sources", tone: "muted" },
  refer: { label: "Safety rule · ask your Vaidya", tone: "warn" },
  refer_with_source: { label: "Safety note · with sources", tone: "warn" },
  emergency: { label: "Emergency", tone: "danger" },
}

/** Answer text with inline citations: each [n] opens the verse on hover or tap. */
export function CitedText({ text, sources }: { text: string; sources: Verse[] }) {
  const parts = text.split(/(\[\d+\])/g)
  return (
    <p className="text-[15px] leading-7">
      {parts.map((p, i) => {
        const m = p.match(/^\[(\d+)\]$/)
        const v = m && sources[+m[1] - 1]
        if (!m) return <span key={i}>{p}</span>
        if (!v) return <sup key={i}>{p}</sup>
        return (
          <HoverCard key={i}>
            <HoverCardTrigger render={<button className="mx-0.5 inline-flex -translate-y-0.5 items-center rounded-md bg-warn-soft px-1.5 text-[11px] font-bold text-warn ring-1 ring-saffron/40 hover:bg-saffron/25" />}>
              {v.cite}
            </HoverCardTrigger>
            <HoverCardContent className="w-96 p-0"><VerseBody v={v} className="rounded-xl" /></HoverCardContent>
          </HoverCard>
        )
      })}
    </p>
  )
}

export function ModeBadge({ mode }: { mode: string }) {
  const m = MODE[mode] || { label: mode, tone: "muted" }
  const Icon = { ok: ShieldCheck, warn: ShieldAlert, danger: Siren, muted: CircleSlash }[m.tone]
  return <Badge variant="outline" className={cn("gap-1 font-semibold", { ok: "border-brand/30 bg-brand-soft text-brand", warn: "border-saffron/50 bg-warn-soft text-warn", danger: "border-destructive/40 bg-destructive/10 text-destructive", muted: "" }[m.tone])}><Icon className="size-3" />{m.label}</Badge>
}

export function GranthAnswer({ r, lang = "en", showChecks = true }: { r: Answer; lang?: string; showChecks?: boolean }) {
  return (
    <div className="flex flex-col gap-3">
      <div className="flex flex-wrap items-center gap-2"><ModeBadge mode={r.mode} />{r.safety && <ModeBadge mode={r.safety} />}{showChecks && <span className="text-xs text-muted-foreground num">{r.ms} ms · audit {r.audit_id}</span>}</div>
      <div className={cn(r.mode === "emergency" && "rounded-xl bg-destructive/10 p-3 font-semibold text-destructive")}><CitedText text={r.answer} sources={r.sources} /></div>
      <Speak text={r.answer} lang={lang} />
      {r.sources.length > 0 && <div className="grid gap-2">{r.sources.map((s, i) => <VerseBody key={s.id} v={s} n={i + 1} />)}</div>}
      {showChecks && (
        <div className="flex flex-wrap gap-1.5">
          {r.checks.map(c => <Badge key={c.name} variant="secondary" className="font-medium" title={c.detail}>{c.name}: <b className="ml-1">{c.result}</b></Badge>)}
        </div>
      )}
      <p className="text-xs text-muted-foreground">{r.disclaimer}</p>
    </div>
  )
}

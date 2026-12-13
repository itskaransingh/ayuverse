// Screens added after the Panchakarma practitioner review (6 Dec 2026):
// digital consent (modelled on a hospital consent form), About Panchakarma, signature pad, photo zoom.
import { useEffect, useRef, useState } from "react"
import { Eraser, FileSignature, Maximize2 } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Checkbox } from "@/components/ui/checkbox"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Dialog, DialogContent, DialogTitle } from "@/components/ui/dialog"
import { Eyebrow, Speak, VerseRef, type Verse } from "@/components/app/bits"
import { cn } from "@/lib/utils"

/** Finger or mouse signature. Calls onChange with a PNG data URL, or "" when cleared. */
export function SignaturePad({ onChange, className }: { onChange: (v: string) => void; className?: string }) {
  const ref = useRef<HTMLCanvasElement>(null)
  const drawing = useRef(false)
  const [empty, setEmpty] = useState(true)
  useEffect(() => {
    const cv = ref.current!, r = cv.getBoundingClientRect(), s = window.devicePixelRatio || 1
    cv.width = r.width * s; cv.height = r.height * s
    const g = cv.getContext("2d")!; g.scale(s, s); g.lineWidth = 2.5; g.lineCap = "round"; g.lineJoin = "round"; g.strokeStyle = "#111"
  }, [])
  const pos = (e: React.PointerEvent) => { const r = ref.current!.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top] }
  const down = (e: React.PointerEvent) => { e.preventDefault(); ref.current!.setPointerCapture(e.pointerId); drawing.current = true; const g = ref.current!.getContext("2d")!; const [x, y] = pos(e); g.beginPath(); g.moveTo(x, y) }
  const move = (e: React.PointerEvent) => { if (!drawing.current) return; const g = ref.current!.getContext("2d")!; const [x, y] = pos(e); g.lineTo(x, y); g.stroke(); if (empty) setEmpty(false) }
  const up = () => { if (!drawing.current) return; drawing.current = false; if (!empty) onChange(ref.current!.toDataURL("image/png")) }
  const clear = () => { const cv = ref.current!; cv.getContext("2d")!.clearRect(0, 0, cv.width, cv.height); setEmpty(true); onChange("") }
  return (
    <div className={cn("relative", className)}>
      <canvas ref={ref} onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerLeave={up}
        className="h-32 w-full touch-none rounded-xl border-2 border-dashed bg-background" aria-label="Sign here" />
      {empty && <span className="pointer-events-none absolute inset-0 flex items-center justify-center text-sm text-muted-foreground">Sign here with your finger</span>}
      {!empty && <Button size="xs" variant="ghost" className="absolute top-1 right-1" onClick={clear}><Eraser />Clear</Button>}
    </div>
  )
}

const LANGS: [string, string][] = [["en", "English"], ["hi", "हिन्दी"], ["mr", "मराठी"]]

/** Digital consent. Clause by clause from the hospital form: no guarantee, not fully safe, extra procedures may be needed,
 *  optional photo and video, read myself or read to me, then name, mobile and signature. */
export function ConsentForm({ forms, kind, appLang, onSign }: { forms: Record<string, any>; kind: string; appLang: string; onSign: (b: any) => Promise<any> }) {
  const [lang, setLang] = useState(appLang in forms ? appLang : "en")
  const F = forms[lang]
  const [ticks, setTicks] = useState<Record<string, boolean>>({})
  const [media, setMedia] = useState(false)
  const [mode, setMode] = useState<string>("")
  const [name, setName] = useState(""), [mobile, setMobile] = useState(""), [sig, setSig] = useState("")
  const [busy, setBusy] = useState(false)
  const allTicked = F.clauses.every((c: any) => ticks[c.key])
  const ready = allTicked && mode && name.trim() && sig
  const fill = (s: string) => s.replace("{name}", name.trim() || "________").replace("{vaidya}", F.vaidya || "")
  return (
    <Card className="gap-0 overflow-hidden rounded-2xl py-0 shadow-none">
      <div className="bg-brand px-5 py-4 text-white">
        <div className="text-[11px] font-bold tracking-[0.08em] uppercase opacity-75">{kind === "snehapana" ? "Consent 1 of 2 · before Snehapana" : "Consent 2 of 2 · before the procedure"}</div>
        <p className="mt-2 text-[15px] leading-relaxed">{F.explain}</p>
        <Speak className="text-white hover:bg-white/15 hover:text-white" lang={lang} text={F.explain} />
      </div>
      <CardContent className="flex flex-col gap-4 p-5">
        <div className="grid grid-cols-3 gap-1.5">{LANGS.map(([k, l]) => <Button key={k} size="sm" variant={lang === k ? "default" : "outline"} onClick={() => setLang(k)}>{l}</Button>)}</div>
        <div className="rounded-xl border bg-muted/30 p-4">
          <div className="flex items-baseline justify-between gap-2"><div className="font-bold">{F.title}</div><div className="text-xs text-muted-foreground">{new Date().toLocaleDateString([], { day: "numeric", month: "short", year: "numeric" })}</div></div>
          <div className="text-xs text-muted-foreground">{F.clinic}</div>
          <p className="mt-3 text-[15px] leading-relaxed">{fill(F.intro)}</p>
          <dl className="mt-3 grid gap-1.5 text-sm"><div><dt className="inline font-semibold">{F.illness_label}: </dt><dd className="inline">{F.illness}</dd></div>
            <div><dt className="inline font-semibold">{F.treatment_label}: </dt><dd className="inline">{F.treatment}</dd></div></dl>
          <Speak lang={lang} className="mt-1" text={[fill(F.intro), ...F.clauses.map((c: any) => c.text), F.final].join(" ")} />
        </div>
        {F.clauses.map((c: any, i: number) => (
          <Label key={c.key} className="flex items-start gap-3 text-[15px] leading-snug font-normal"><Checkbox className="mt-0.5" checked={!!ticks[c.key]} onCheckedChange={v => setTicks({ ...ticks, [c.key]: !!v })} /><span><b>{i + 2}.</b> {c.text}</span></Label>
        ))}
        <Label className="flex items-start gap-3 rounded-xl bg-muted/50 p-3 text-sm leading-snug font-normal"><Checkbox className="mt-0.5" checked={media} onCheckedChange={v => setMedia(!!v)} />{F.media}</Label>
        <div className="grid gap-2">{[["self", F.read_self], ["read_to_me", F.read_to_me]].map(([k, l]) => (
          <Button key={k} variant={mode === k ? "default" : "outline"} className="h-auto min-h-11 justify-start py-2 text-left whitespace-normal" onClick={() => setMode(k)}>{l}</Button>))}</div>
        <p className="text-[15px] font-semibold">{F.final}</p>
        <div className="grid grid-cols-[1fr_9rem] gap-2"><Input className="h-11" placeholder="Full name" value={name} onChange={e => setName(e.target.value)} /><Input className="h-11" inputMode="tel" placeholder="Mobile" value={mobile} onChange={e => setMobile(e.target.value)} /></div>
        <SignaturePad onChange={setSig} />
        <Button size="lg" className="h-12 text-base" disabled={!ready || busy} onClick={async () => { setBusy(true); try { await onSign({ kind, lang, clauses: F.clauses.filter((c: any) => ticks[c.key]).map((c: any) => c.key), media, read_mode: mode, name, mobile, signature: sig }) } finally { setBusy(false) } }}>
          <FileSignature />Sign consent</Button>
        {!ready && <p className="-mt-2 text-center text-xs text-muted-foreground">Tick every statement, choose how you read it, type your name and sign.</p>}
      </CardContent>
    </Card>
  )
}

/** What Panchakarma is, the three stages of this course, and where the patient is now. */
export function AboutPanchakarma({ info, verse, lang, compact = false }: { info: any; verse?: Verse; lang: string; compact?: boolean }) {
  const [open, setOpen] = useState(!compact)
  const idx = info.stages.findIndex((s: any) => s.key === info.current)
  return (
    <Card className="gap-0 rounded-2xl py-0 shadow-none"><CardContent className="p-5">
      <Eyebrow>{lang === "hi" ? "आपका उपचार" : "Your treatment"}</Eyebrow>
      <h2 className="mt-1 text-2xl font-bold tracking-tight">{info.title}</h2>
      {open ? <p className="mt-2 text-[15px] leading-relaxed">{info.body}</p>
        : <button className="mt-1 text-sm font-semibold text-brand" onClick={() => setOpen(true)}>{lang === "hi" ? "पूरा पढ़ें" : "Read more"}</button>}
      <ol className="mt-4 flex flex-col">
        {info.stages.map((s: any, i: number) => (
          <li key={s.key} className="relative flex gap-3 pb-4 last:pb-0">
            {i < info.stages.length - 1 && <span className={cn("absolute top-8 left-[15px] h-[calc(100%-2rem)] w-0.5", i < idx ? "bg-brand" : "bg-border")} />}
            <span className={cn("num z-10 flex size-8 flex-none items-center justify-center rounded-full text-sm font-bold", i === idx ? "bg-brand text-white ring-4 ring-brand/20" : i < idx ? "bg-brand/80 text-white" : "bg-muted text-muted-foreground")}>{i + 1}</span>
            <div className="min-w-0 flex-1">
              <div className="flex flex-wrap items-baseline gap-x-2"><span className="font-bold">{s.name}</span>{i === idx && <span className="rounded-full bg-brand-soft px-2 py-0.5 text-[11px] font-bold text-brand">{lang === "hi" ? "आप यहाँ हैं" : "You are here"}</span>}</div>
              <div className="text-xs text-muted-foreground">{s.where}</div>
              {(open || i === idx) && <p className="mt-1 text-sm leading-relaxed">{s.text}</p>}
            </div>
          </li>))}
      </ol>
      <Speak lang={lang} text={[info.title, info.body, ...info.stages.map((s: any) => `${s.name}. ${s.text}`)].join(" ")} />
      <VerseRef v={verse} />
    </CardContent></Card>
  )
}

/** A thumbnail that opens full size. */
export function PhotoZoom({ src, className, alt = "Meal photo" }: { src: string; className?: string; alt?: string }) {
  const [o, setO] = useState(false)
  return <>
    <button type="button" onClick={e => { e.stopPropagation(); setO(true) }} className={cn("group relative flex-none overflow-hidden rounded-lg", className)} aria-label="Open photo">
      <img src={src} alt={alt} className="size-full object-cover" />
      <span className="absolute inset-0 flex items-center justify-center bg-black/0 text-white opacity-0 transition group-hover:bg-black/30 group-hover:opacity-100"><Maximize2 className="size-4" /></span>
    </button>
    <Dialog open={o} onOpenChange={setO}>
      <DialogContent className="max-w-2xl p-2"><DialogTitle className="sr-only">{alt}</DialogTitle><img src={src} alt={alt} className="max-h-[80dvh] w-full rounded-lg object-contain" /></DialogContent>
    </Dialog>
  </>
}

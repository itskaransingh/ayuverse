import { useCallback, useEffect, useState, type ReactNode } from "react"
import { useSearchParams, Link } from "react-router-dom"
import { AlertTriangle, Ban, Check, ExternalLink, Send } from "lucide-react"
import { toast } from "sonner"
import { TopBar } from "@/components/app/TopBar"
import { Eyebrow, VerseRef } from "@/components/app/bits"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Card, CardContent } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Progress } from "@/components/ui/progress"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Message, MessageContent, MessageFooter } from "@/components/ui/message"
import { Bubble, BubbleContent } from "@/components/ui/bubble"
import { Composer } from "@/components/app/Composer"
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle } from "@/components/ui/sheet"
import { api, fmtTime } from "@/lib/api"
import { cn } from "@/lib/utils"

const SEV: Record<string, string> = { critical: "bg-destructive text-white", high: "bg-destructive/12 text-destructive", medium: "bg-warn-soft text-warn", low: "bg-muted text-muted-foreground" }
const Sev = ({ s }: { s: string }) => <span className={cn("rounded-full px-2 py-0.5 text-[11px] font-bold uppercase", SEV[s] || SEV.low)}>{s}</span>

function Panel({ title, children, className, action }: { title: ReactNode; children: ReactNode; className?: string; action?: ReactNode }) {
  return <Card className={cn("gap-0 rounded-2xl py-0 shadow-none", className)}><CardContent className="p-5"><div className="mb-3 flex items-center justify-between gap-2"><Eyebrow>{title}</Eyebrow>{action}</div>{children}</CardContent></Card>
}

export default function Console() {
  const [sp, setSp] = useSearchParams()
  const [list, setList] = useState<any[]>([])
  const [D, setD] = useState<any>(null)
  const cur = sp.get("c") || list[0]?.course
  const load = useCallback(async () => {
    const ps = await api<any[]>("/api/v/patients"); setList(ps)
    const id = sp.get("c") || ps[0]?.course; if (id) setD(await api(`/api/v/course/${id}`))
  }, [sp])
  useEffect(() => { load().catch(e => toast.error(e.message)) }, [load])
  const act = async (path: string, body: any, msg?: string) => { try { await api(path, body); if (msg) toast.success(msg); await load() } catch (e: any) { toast.error(e.message) } }

  return (
    <div className="min-h-dvh">
      <TopBar letter="V" title="Vaidya Console" sub="Shanti Ayurveda Clinic · demo data" />
      <div className="mx-auto grid max-w-7xl gap-6 px-4 py-6 sm:px-6 lg:grid-cols-[300px_1fr]">
        <aside className="flex flex-col gap-2 lg:sticky lg:top-22 lg:self-start">
          <Eyebrow className="px-1">Patients · by alert</Eyebrow>
          {list.map(p => (
            <button key={p.course} onClick={() => setSp({ c: p.course })} className={cn("rounded-2xl border bg-card p-4 text-left transition-all hover:border-foreground/30", p.course === cur && "border-foreground ring-1 ring-foreground")}>
              <div className="flex items-center gap-2"><span className="flex-1 font-bold tracking-tight">{p.name}</span>{p.alerts[0] && <Sev s={p.alerts[0].severity} />}</div>
              <div className="mt-0.5 text-xs text-muted-foreground capitalize">{p.age}{p.sex} · {p.procedure} · {p.phase} · day {p.day}</div>
              {p.phase === "snehapana" && <div className="mt-3 flex items-center gap-2"><Progress value={(100 * p.signs_present) / p.signs_total} className="flex-1" /><span className="num text-xs font-semibold">{p.signs_present}/{p.signs_total}</span></div>}
            </button>
          ))}
        </aside>
        {D && <Detail D={D} act={act} />}
      </div>
    </div>
  )
}

function Detail({ D, act }: any) {
  const c = D.course, p = D.patient, cid = c.id
  const [ml, setMl] = useState<string>(D.today_dose?.ml?.toString() || "")
  const [note, setNote] = useState("")
  const [nurse, setNurse] = useState(false)
  useEffect(() => { setMl(D.today_dose?.ml?.toString() || "") }, [cid])
  const maxDig = Math.max(1, ...D.doses.map((d: any) => d.digest_min || 0))
  return (
    <div className="flex min-w-0 flex-col gap-4">
      <div className="flex flex-wrap items-end gap-4">
        <div className="flex-1">
          <h1 className="text-3xl font-bold tracking-tight">{p.name} <span className="text-muted-foreground">· {p.age}{p.sex}</span></h1>
          <div className="mt-1 flex flex-wrap gap-1.5">
            <Badge className="capitalize">{c.procedure}</Badge><Badge variant="secondary" className="capitalize">{c.phase}</Badge><Badge variant="outline">Day {D.day}</Badge>
            {c.samyak_day && <Badge variant="outline" className="border-brand/30 text-brand">Samyak on day {c.samyak_day}</Badge>}
          </div>
        </div>
        <Button variant="outline" render={<Link to={`/patient?t=${c.token}`} target="_blank" />}><ExternalLink />Patient app</Button>
      </div>

      <div className="grid gap-px overflow-hidden rounded-2xl border bg-border sm:grid-cols-4">
        {[["Prakṛti", p.prakriti], ["Deśa", p.desha], ["Ṛtu", p.ritu], ["Koṣṭha", p.koshtha]].map(([k, v]) => <div key={k} className="bg-card p-4"><Eyebrow>{k}</Eyebrow><div className="mt-1 font-semibold">{v || "–"}</div></div>)}
        <div className="bg-card p-4 sm:col-span-2"><Eyebrow>Diagnosis</Eyebrow><div className="mt-1 text-sm">{(p.diagnosis || []).map((d: any) => <div key={d.display}><b>{d.display}</b> <span className="text-muted-foreground">{d.system}</span></div>)}</div></div>
        <div className="bg-card p-4 sm:col-span-2"><Eyebrow>History</Eyebrow><div className="mt-1 text-sm capitalize">{Object.entries(p.history || {}).filter(([, v]) => v).map(([k]) => k.replace("_", " ")).join(", ") || "Nothing flagged"}</div></div>
      </div>

      {D.alerts.length > 0 && (
        <Panel title={<span className="text-destructive">Alerts</span>} className="border-destructive/30">
          <div className="flex flex-col divide-y">{D.alerts.map((a: any, i: number) => (
            <div key={i} className="flex items-start gap-3 py-2.5 first:pt-0 last:pb-0"><AlertTriangle className="mt-0.5 size-4 flex-none text-destructive" /><div className="flex-1 text-sm"><span className="font-semibold">{a.text}</span> {a.source && <span className="text-muted-foreground">({a.source})</span>}</div><Sev s={a.severity} />
              {a.id && <Button size="sm" variant="outline" onClick={() => act(`/api/v/alerts/${a.id}/resolve`, {})}>Resolve</Button>}</div>))}</div>
        </Panel>
      )}

      <Panel title="Eligibility · you decide, the app never clears a patient">
        {D.eligibility.length ? <div className="flex flex-col gap-2">{D.eligibility.map((e: any) => <div key={e.field} className="flex gap-3 text-sm">{e.level === "block" ? <Ban className="size-4 flex-none text-destructive" /> : <AlertTriangle className="size-4 flex-none text-warn" />}<div><b>{e.field}.</b> {e.why} <span className="text-muted-foreground">{e.source}</span></div></div>)}</div>
          : <p className="text-sm text-muted-foreground">No contraindication flagged from the recorded history. Confirm on examination.</p>}
      </Panel>

      {(c.phase === "snehapana" || c.phase === "bridge") && (
        <div className="grid gap-4 xl:grid-cols-2">
          <Panel title="Dose ladder and digestion">
            <div className="flex h-40 items-end gap-2">{D.doses.map((d: any) => (
              <div key={d.day} className="flex flex-1 flex-col items-center gap-1">
                <span className="num text-xs font-bold">{d.ml}</span>
                <div className={cn("w-full rounded-t-md", d.status === "taken" ? "bg-brand" : "bg-brand/25 outline-1 outline-brand/40 outline-dashed")} style={{ height: `${16 + d.ml / 1.5}px` }} />
                <div className="w-full rounded-b-md bg-saffron/80" style={{ height: `${d.digest_min ? 4 + (36 * d.digest_min) / maxDig : 2}px` }} />
                <span className="num text-[10px] text-muted-foreground">{d.digest_min ? `${(d.digest_min / 60).toFixed(1)}h` : "–"}</span>
              </div>))}</div>
            <div className="mt-3 flex gap-4 text-xs text-muted-foreground"><span className="flex items-center gap-1.5"><i className="size-2.5 rounded-sm bg-brand" />Dose (ml)</span><span className="flex items-center gap-1.5"><i className="size-2.5 rounded-sm bg-saffron" />Hours to hunger</span></div>
          </Panel>
          <Panel title="Readiness signs · CS Su 13/57–59, AH Su 16/31">
            <div className="flex flex-col gap-2">{D.signs.map((s: any) => (
              <div key={s.key} className="flex items-center gap-3 text-sm"><span className={cn("flex size-5 flex-none items-center justify-center rounded-md", s.present ? "bg-brand text-white" : "border-2")}>{s.present && <Check className="size-3.5" />}</span>
                <span className="flex-1">{s.label} <span className="deva text-muted-foreground">{s.sanskrit}</span></span><span className="text-xs text-muted-foreground">{s.who === "vaidya" ? "you assess" : "check-in"}</span></div>))}</div>
            {D.excess_flag && <p className="mt-3 rounded-lg bg-destructive/10 p-2 text-sm font-semibold text-destructive">Signs of excess oleation reported.</p>}
            <VerseRef v={D.signs[0].verse} />
          </Panel>
        </div>
      )}

      {c.phase === "snehapana" && (
        <Panel title={`Set today's dose · day ${D.day} of max 7`} className="border-foreground/20">
          <div className="flex flex-wrap gap-2">
            <div className="relative w-32"><Input type="number" className="h-11 pr-9 text-lg font-bold" value={ml} onChange={e => setMl(e.target.value)} /><span className="absolute top-3 right-3 text-sm text-muted-foreground">ml</span></div>
            <Input className="h-11 min-w-60 flex-1" placeholder="Note to the patient, e.g. mix into hot rice gruel" value={note} onChange={e => setNote(e.target.value)} />
            <Button size="lg" className="h-11 px-5" disabled={!ml} onClick={() => act(`/api/v/course/${cid}/dose`, { ml: +ml, note: note || null }, "Dose set. The patient is notified.")}>Set dose</Button>
          </div>
          <div className="mt-3 flex flex-wrap items-center gap-3"><Button variant="outline" onClick={() => confirm("Declare samyak snigdha and end Snehapana?") && act(`/api/v/course/${cid}/samyak`, {}, "Samyak snigdha declared")}>Declare samyak snigdha</Button><span className="text-sm text-muted-foreground">Moves the patient to the rest day before {c.procedure}. Granth and Saathi never suggest a dose.</span></div>
        </Panel>
      )}

      {(c.phase === "bridge" || c.samyak_day) && c.phase !== "samsarjana" && (
        <Panel title="Vamana day">
          <p className="text-sm">{c.vamana_consent?.signed ? <span className="font-semibold text-brand">✓ Patient consent signed {fmtTime(c.vamana_consent.at)}</span> : "Waiting for the patient's consent, sent to Saathi the day before."}</p>
          <div className="mt-3 flex flex-wrap gap-2"><Button variant="outline" onClick={() => setNurse(true)}>Open nurse form</Button>
            {["pravara", "madhyama", "avara"].map(g => <Button key={g} className="capitalize" onClick={() => act(`/api/v/course/${cid}/grade`, { grade: g }, "Recovery diet sent to the patient")}>Grade: {g}</Button>)}</div>
        </Panel>
      )}

      {D.records?.map((r: any, i: number) => (
        <Panel key={i} title="Vamana day record · nurse">
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-4">{[["Drug time", r.drug_time], ["Input", `${r.input_ml} ml`], ["Output", `${r.output_ml} ml`], ["Vegas", r.vegas], ["Antiki", r.antiki], ["Complications", r.complications]].map(([k, v]) => <div key={k}><div className="text-xs text-muted-foreground">{k}</div><div className="num text-lg font-bold capitalize">{v}</div></div>)}</div>
          <p className="mt-3 text-sm text-muted-foreground">Vitals · before {r.vitals?.before} · during {r.vitals?.during} · after {r.vitals?.after}</p>
        </Panel>
      ))}

      {D.plan && (
        <Panel title={`Recovery diet · ${D.plan.label}`} action={<span className="num text-sm font-bold">{D.plan.slots.filter((s: any) => s.status === "done").length} / {D.plan.meals} meals · care day {D.care.day}/{D.care.days}</span>}>
          <div className="flex flex-wrap gap-1.5">{D.plan.slots.map((s: any) => <div key={s.n} title={s.local} className={cn("flex items-center gap-1.5 rounded-lg border px-2.5 py-1.5 text-xs font-semibold", s.status === "done" ? "border-brand/30 bg-brand-soft text-brand" : "text-muted-foreground")}>{s.n}. {s.en}{s.photo && <img src={s.photo} className="size-6 rounded object-cover" />}</div>)}</div>
          <p className="mt-2 text-xs text-muted-foreground">{D.plan.note}</p>
        </Panel>
      )}

      <div className="grid gap-4 xl:grid-cols-2">
        <Panel title="Evening check-ins">
          <Table><TableHeader><TableRow>{["Day", "Stool", "Oily", "Gas", "Ghee", "Hunger"].map(h => <TableHead key={h}>{h}</TableHead>)}</TableRow></TableHeader>
            <TableBody>{D.checkins.length ? D.checkins.map((k: any) => <TableRow key={k.day}><TableCell className="num font-bold">{k.day}</TableCell><TableCell>{k.answers.stool}</TableCell><TableCell>{k.answers.oily}</TableCell><TableCell>{k.answers.flatus}</TableCell><TableCell className={cn(["nausea", "vomit"].includes(k.answers.ghee_feeling) && "font-semibold text-warn")}>{k.answers.ghee_feeling}</TableCell><TableCell>{k.answers.hunger_ok ? "yes" : "no"}</TableCell></TableRow>)
              : <TableRow><TableCell colSpan={6} className="text-muted-foreground">None yet</TableCell></TableRow>}</TableBody></Table>
        </Panel>
        <Panel title="Messages">
          <div className="flex max-h-80 flex-col gap-3 overflow-y-auto pb-2">{D.messages.map((m: any) => (
            <Message key={m.id} align={m.from === "vaidya" ? "end" : "start"}><MessageContent><Bubble variant={m.from === "vaidya" ? "default" : "muted"}><BubbleContent>{m.text}</BubbleContent></Bubble><MessageFooter>{m.from} · {fmtTime(m.at)}</MessageFooter></MessageContent></Message>))}</div>
          <Composer placeholder="Reply to the patient" onSend={t => act(`/api/v/course/${cid}/message`, { text: t })} />
        </Panel>
      </div>

      <NurseSheet open={nurse} onOpenChange={setNurse} onSave={(b: any) => { setNurse(false); act(`/api/v/course/${cid}/nurse`, b, "Record saved") }} />
    </div>
  )
}

function NurseSheet({ open, onOpenChange, onSave }: any) {
  const [f, setF] = useState<Record<string, string>>({ antiki: "pittanta", complications: "None" })
  const F = (k: string, l: string, type = "text") => <div className="grid gap-1.5"><Label>{l}</Label><Input type={type} value={f[k] || ""} onChange={e => setF({ ...f, [k]: e.target.value })} /></div>
  return (
    <Sheet open={open} onOpenChange={onOpenChange}>
      <SheetContent className="overflow-y-auto sm:max-w-md">
        <SheetHeader><SheetTitle className="text-xl font-bold">Vamana-day nurse form</SheetTitle><SheetDescription>Emergency drugs are not suggested here. The clinic follows its own protocol.</SheetDescription></SheetHeader>
        <div className="grid gap-4 px-4">
          <div className="grid grid-cols-2 gap-3">{F("drug_time", "Drug time", "time")}{F("vegas", "Vegas (bouts)", "number")}{F("input_ml", "Input (ml)", "number")}{F("output_ml", "Output (ml)", "number")}</div>
          {F("antiki", "Antiki (end point)")}{F("complications", "Complications")}
          {F("v1", "BP / pulse before")}{F("v2", "During")}{F("v3", "After")}
          <Button size="lg" onClick={() => onSave({ drug_time: f.drug_time, input_ml: +f.input_ml || 0, output_ml: +f.output_ml || 0, vegas: +f.vegas || 0, antiki: f.antiki, complications: f.complications, vitals: { before: f.v1, during: f.v2, after: f.v3 }, by: "Nurse" })}><Send />Save record</Button>
        </div>
      </SheetContent>
    </Sheet>
  )
}

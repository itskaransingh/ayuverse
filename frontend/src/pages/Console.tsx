import { useCallback, useEffect, useState, type ReactNode } from "react"
import { useSearchParams, Link } from "react-router-dom"
import { AlertTriangle, Ban, Camera, Check, ClipboardList, ExternalLink, FileSignature, NotebookPen } from "lucide-react"
import { toast } from "sonner"
import { TopBar } from "@/components/app/TopBar"
import { Eyebrow, VerseRef } from "@/components/app/bits"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Card, CardContent } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Progress } from "@/components/ui/progress"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Message, MessageContent, MessageFooter } from "@/components/ui/message"
import { Bubble, BubbleContent } from "@/components/ui/bubble"
import { Composer } from "@/components/app/Composer"
import { api, fmtTime } from "@/lib/api"
import { cn } from "@/lib/utils"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from "@/components/ui/dialog"
import { ProcedureLog } from "@/components/app/procedure"
import { PhotoZoom } from "@/components/app/clinic"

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
  const [consentView, setConsentView] = useState<string | null>(null)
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
            {["snehapana", "vamana"].map(k => { const r = D.consents?.[k]; const name = k === "snehapana" ? "Consent 1" : "Consent 2"
              return <button key={k} onClick={() => setConsentView(k)}><Badge variant="outline" className={cn("cursor-pointer gap-1", r?.signed ? "border-brand/30 text-brand" : "text-muted-foreground")}><FileSignature />{name}: {r?.signed ? (r.via === "paper" ? "paper" : "signed") + (r.countersigned_by ? ", countersigned" : "") : "waiting"}</Badge></button> })}
          </div>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button variant={D.case_paper?.status === "accepted" ? "outline" : "default"} render={<Link to={`/case?c=${cid}`} />}><ClipboardList />Case paper
            <span className={cn("rounded-full px-1.5 text-[11px] font-bold", D.case_paper?.status === "accepted" ? "bg-brand/12 text-brand" : "bg-background/20")}>{D.case_paper?.status === "accepted" ? "✓ accepted" : D.case_paper?.status === "draft" ? "draft" : "to fill"}</span></Button>
          <Button variant="outline" render={<Link to={`/patient?t=${c.token}`} target="_blank" />}><ExternalLink />Patient app</Button>
        </div>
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
                <span className="num text-[10px] text-muted-foreground" title={d.ate_between?.value ? `Ate before hunger: ${d.ate_between.what || "yes"}` : undefined}>{d.digest_min ? `${(d.digest_min / 60).toFixed(1)}h` : "–"}{d.ate_between?.value && <b className="text-warn">*</b>}</span>
              </div>))}</div>
            <div className="mt-3 flex gap-4 text-xs text-muted-foreground"><span className="flex items-center gap-1.5"><i className="size-2.5 rounded-sm bg-brand" />Dose (ml)</span><span className="flex items-center gap-1.5"><i className="size-2.5 rounded-sm bg-saffron" />Hours to real hunger</span><span><b className="text-warn">*</b> ate or drank before hunger</span></div>
            <p className="mt-2 text-xs text-muted-foreground">For your reading only. The app never suggests a dose.</p>
            {D.today_dose && D.today_dose.status !== "taken" && (D.today_dose.stool_morning === false || D.today_dose.dinner_digested === false) && <p className="mt-2 rounded-lg bg-warn-soft p-2 text-sm font-semibold text-warn">Today: {[D.today_dose.stool_morning === false && "no stool yet this morning", D.today_dose.dinner_digested === false && "last night's dinner not digested"].filter(Boolean).join(", ")}. Patient is waiting.</p>}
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

      {(c.phase === "bridge" || c.samyak_day) && (
        <Panel title={`${c.procedure} day · nurse and Vaidya`} className={c.phase === "bridge" ? "border-foreground/20" : ""}>
          <Tabs defaultValue="log">
            <TabsList><TabsTrigger value="log">Procedure log</TabsTrigger><TabsTrigger value="consent">Consents</TabsTrigger></TabsList>
            <TabsContent value="log" className="pt-3"><ProcedureLog D={D} act={act} /></TabsContent>
            <TabsContent value="consent" className="pt-3"><ConsentStatus D={D} act={act} open={setConsentView} /></TabsContent>
          </Tabs>
          {!c.grade && <div className="mt-4 border-t pt-4">
            <Eyebrow>Grade of shuddhi · chosen after the procedure</Eyebrow>
            {D.log?.status !== "saved" ? <p className="mt-2 text-sm text-muted-foreground">Save the procedure log first. Then choose the grade here.</p> : <>
              <p className="mt-2 text-sm">{D.log.vegas} vegas logged{D.vega_reference && <span className="text-muted-foreground"> · classical reference: avara {D.vega_reference.avara}, madhyama {D.vega_reference.madhyama}, pravara {D.vega_reference.pravara}. {D.vega_reference.end}.</span>} You decide.</p>
              <div className="mt-3 flex flex-wrap gap-2">{["pravara", "madhyama", "avara"].map(g => <Button key={g} className="capitalize" onClick={() => act(`/api/v/course/${cid}/grade`, { grade: g }, "Recovery diet sent to the patient")}>Grade: {g}</Button>)}</div></>}
            {!D.consents?.vamana?.signed && <p className="mt-3 text-sm font-semibold text-warn">Consent 2 is not signed yet.</p>}
          </div>}
        </Panel>
      )}

      {D.plan && (
        <Panel title={`Recovery diet · ${D.plan.label}`} action={<span className="num text-sm font-bold">{D.plan.slots.filter((s: any) => s.status === "done").length} / {D.plan.meals} meals · care day {D.care.day}/{D.care.days}</span>}>
          <div className="flex flex-col divide-y">{D.plan.slots.map((s: any) => <MealRow key={s.n} s={s} cid={cid} act={act} />)}</div>
          <p className="mt-2 text-xs text-muted-foreground">{D.plan.note}</p>
        </Panel>
      )}

      <div className="grid gap-4 xl:grid-cols-2">
        <Panel title="Evening check-ins">
          <Table><TableHeader><TableRow>{["Day", "Stool", "Oily", "Gas", "Ghee", "Sleep", "Hunger"].map(h => <TableHead key={h}>{h}</TableHead>)}</TableRow></TableHeader>
            <TableBody>{D.checkins.length ? D.checkins.map((k: any) => <TableRow key={k.day}><TableCell className="num font-bold">{k.day}</TableCell><TableCell>{k.answers.stool}</TableCell><TableCell>{k.answers.oily}</TableCell><TableCell>{k.answers.flatus}</TableCell><TableCell className={cn(["nausea", "vomit"].includes(k.answers.ghee_feeling) && "font-semibold text-warn")}>{k.answers.ghee_feeling}</TableCell><TableCell className={cn(["interrupted", "difficult"].includes(k.answers.sleep) && "font-semibold text-warn")}>{k.answers.sleep || "–"}</TableCell><TableCell>{k.answers.hunger_ok ? "yes" : "no"}</TableCell></TableRow>)
              : <TableRow><TableCell colSpan={7} className="text-muted-foreground">None yet</TableCell></TableRow>}</TableBody></Table>
        </Panel>
        <Panel title="Messages">
          <div className="flex max-h-80 flex-col gap-3 overflow-y-auto pb-2">{D.messages.map((m: any) => (
            <Message key={m.id} align={m.from === "vaidya" ? "end" : "start"}><MessageContent><Bubble variant={m.from === "vaidya" ? "default" : "muted"}><BubbleContent>{m.text}</BubbleContent></Bubble><MessageFooter>{m.from} · {fmtTime(m.at)}</MessageFooter></MessageContent></Message>))}</div>
          <Composer placeholder="Reply to the patient" onSend={t => act(`/api/v/course/${cid}/message`, { text: t })} />
        </Panel>
      </div>

      <ConsentDialog D={D} kind={consentView} onClose={() => setConsentView(null)} act={act} />
    </div>
  )
}

function MealRow({ s, cid, act }: any) {
  const [edit, setEdit] = useState(false), [txt, setTxt] = useState(s.vaidya_note || "")
  return (
    <div className="flex flex-wrap items-center gap-3 py-2">
      <span className={cn("num flex size-7 flex-none items-center justify-center rounded-full text-xs font-bold", s.status === "done" ? "bg-brand text-white" : "bg-muted text-muted-foreground")}>{s.n}</span>
      <div className="min-w-40 flex-1"><div className="text-sm font-semibold">{s.en} <span className="deva font-normal text-muted-foreground">{s.hi}</span></div>
        <div className="text-xs text-muted-foreground capitalize">Meal {s.n} · {s.time} · {new Date(s.date).toLocaleDateString([], { day: "numeric", month: "short" })}</div></div>
      {s.photo && <PhotoZoom src={s.photo} className="size-10" />}
      {edit ? <div className="flex w-full gap-2 sm:w-auto sm:flex-1"><Input className="h-9" autoFocus placeholder="Note for this patient, e.g. add bottle gourd" value={txt} onChange={e => setTxt(e.target.value)} />
        <Button size="sm" className="h-9" onClick={async () => { await act(`/api/v/course/${cid}/meal_note`, { n: s.n, text: txt }, txt ? "Note sent to the patient" : "Note removed"); setEdit(false) }}>Save</Button></div>
        : s.vaidya_note ? <button className="max-w-72 truncate rounded-lg bg-warn-soft px-2.5 py-1 text-left text-xs font-semibold text-warn" onClick={() => setEdit(true)}>Note: {s.vaidya_note}</button>
        : <Button size="xs" variant="ghost" onClick={() => setEdit(true)}><NotebookPen />Add note</Button>}
    </div>
  )
}

function ConsentStatus({ D, act, open }: any) {
  const cid = D.course.id
  const upload = (kind: string) => {
    const inp = document.createElement("input"); inp.type = "file"; inp.accept = "image/*"
    inp.onchange = () => { const f = inp.files?.[0]; if (!f) return; const img = new Image(); img.onload = () => {
      const cv = document.createElement("canvas"), sc = Math.min(1, 1400 / Math.max(img.width, img.height)); cv.width = img.width * sc; cv.height = img.height * sc
      cv.getContext("2d")!.drawImage(img, 0, 0, cv.width, cv.height); act(`/api/v/course/${cid}/consent/${kind}/paper`, { photo: cv.toDataURL("image/jpeg", 0.75) }, "Paper consent saved") }; img.src = URL.createObjectURL(f) }
    inp.click()
  }
  return (
    <div className="grid gap-3 sm:grid-cols-2">{[["snehapana", "Consent 1 · before Snehapana"], ["vamana", `Consent 2 · before ${D.course.procedure}`]].map(([k, l]) => { const r = D.consents?.[k]
      return (
        <div key={k} className="rounded-xl border p-4">
          <div className="font-semibold">{l}</div>
          {r?.signed ? <>
            <p className="mt-1 text-sm text-brand">✓ Signed {r.via === "paper" ? "on paper (photo)" : "in Saathi"} · {fmtTime(r.at)}</p>
            {r.via === "app" && <p className="text-xs text-muted-foreground">{r.name} · {r.read_mode === "self" ? "read it themselves" : "read to them"} · {({ en: "English", hi: "Hindi", mr: "Marathi" } as any)[r.lang] || r.lang} · photo/video: {r.media ? "allowed" : "not allowed"}</p>}
            <p className="mt-1 text-xs text-muted-foreground">{r.countersigned_by ? `Countersigned by ${r.countersigned_by}` : "Not countersigned yet"}</p>
            <div className="mt-3 flex flex-wrap gap-2"><Button size="sm" variant="outline" onClick={() => open(k)}>View</Button>
              {!r.countersigned_by && <Button size="sm" onClick={() => act(`/api/v/course/${cid}/consent/${k}/countersign`, {}, "Countersigned")}>Countersign</Button>}</div>
          </> : <>
            <p className="mt-1 text-sm text-muted-foreground">Waiting. {k === "vamana" ? "Sent to Saathi the day before." : "Shown when the patient first opens Saathi."}</p>
            <Button size="sm" variant="outline" className="mt-3" onClick={() => upload(k)}><Camera />Upload signed paper form</Button>
          </>}
        </div>) })}</div>
  )
}

function ConsentDialog({ D, kind, onClose, act }: any) {
  const [img, setImg] = useState<any>(null)
  useEffect(() => { setImg(null); if (kind) api(`/api/v/course/${D.course.id}/consent/${kind}/image`).then(setImg).catch(() => {}) }, [kind, D.course.id])
  const r = kind ? D.consents?.[kind] : null
  return (
    <Dialog open={!!kind} onOpenChange={o => !o && onClose()}>
      <DialogContent className="max-w-md">
        <DialogHeader><DialogTitle className="text-xl font-bold">{kind === "snehapana" ? "Consent 1 · before Snehapana" : `Consent 2 · before ${D.course.procedure}`}</DialogTitle>
          <DialogDescription>{r?.signed ? `Signed ${fmtTime(r.at)}${r.via === "paper" ? " on paper" : " in Saathi"}` : "Not signed yet"}</DialogDescription></DialogHeader>
        {r?.signed && r.via === "app" && <div className="grid gap-2 text-sm">
          <div><b>{r.name}</b>{r.mobile && r.mobile !== "demo" && ` · ${r.mobile}`}</div>
          <div>Agreed: no guarantee of success · not fully safe, risk explained · extra procedures may be needed</div>
          <div>Photo and video for teaching: {r.media ? "allowed" : "not allowed"} · {r.read_mode === "self" ? "Read it themselves" : "Read out and explained to them"}</div>
          {img?.signature && <img src={img.signature} alt="Signature" className="mt-2 h-24 rounded-lg border bg-white object-contain" />}
        </div>}
        {img?.photo && <PhotoZoom src={img.photo} alt="Signed paper consent" className="h-64 w-full" />}
        {r?.signed && !r.countersigned_by && <Button onClick={() => act(`/api/v/course/${D.course.id}/consent/${kind}/countersign`, {}, "Countersigned")}><FileSignature />Countersign as {D.course.vaidya}</Button>}
        {r?.countersigned_by && <p className="text-sm text-brand">✓ Countersigned by {r.countersigned_by} · {fmtTime(r.countersigned_at)}</p>}
      </DialogContent>
    </Dialog>
  )
}

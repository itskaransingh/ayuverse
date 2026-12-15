import { useCallback, useEffect, useState, type ReactNode } from "react"
import { Link, useSearchParams } from "react-router-dom"
import { ArrowLeft, CheckCircle2, LockOpen, Printer, Save } from "lucide-react"
import { toast } from "sonner"
import { TopBar } from "@/components/app/TopBar"
import { Eyebrow } from "@/components/app/bits"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Textarea } from "@/components/ui/textarea"
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from "@/components/ui/dialog"
import { api, fmtTime } from "@/lib/api"
import { cn } from "@/lib/utils"

type Paper = Record<string, any>
const GRADES = [["pravara", "Pravara shuddhi", "7 days · 12 meals"], ["madhyama", "Madhyama shuddhi", "5 days · 8 meals"], ["avara", "Avara shuddhi", "3 days · 4 meals"]]

function Section({ n, title, children }: { n: number; title: ReactNode; children: ReactNode }) {
  return (
    <section className="break-inside-avoid rounded-2xl border bg-card p-5 print:rounded-none print:border-x-0 print:p-3">
      <Eyebrow className="mb-3 text-foreground">Section {n} · {title}</Eyebrow>
      {children}
    </section>
  )
}

export default function CasePaper() {
  const [sp] = useSearchParams()
  const cid = sp.get("c") || ""
  const [V, setV] = useState<any>(null)
  const [P, setP] = useState<Paper | null>(null)
  const [dirty, setDirty] = useState(false)
  const [confirmOpen, setConfirmOpen] = useState(false)
  const load = useCallback(async () => { const v = await api(`/api/v/course/${cid}/case`); setV(v); setP(v.paper); setDirty(false) }, [cid])
  useEffect(() => { if (cid) load().catch(e => toast.error(e.message)) }, [cid, load])

  if (!cid) return <div className="p-10 text-center text-muted-foreground">Open a case paper from the <Link className="underline" to="/console">Vaidya Console</Link>.</div>
  if (!P || !V) return null
  const locked = P.status === "accepted"
  const set = (s: string, f: string, v: string) => { setP(p => ({ ...p!, [s]: { ...p![s], [f]: v } })); setDirty(true) }
  const setRow = (i: number, f: string, v: string) => { setP(p => ({ ...p!, purva: p!.purva.map((r: any, j: number) => j === i ? { ...r, [f]: v } : r) })); setDirty(true) }
  const setRemark = (n: number, v: string) => { setP(p => ({ ...p!, diet_remarks: { ...p!.diet_remarks, [n]: v } })); setDirty(true) }
  const call = async (path: string, body: any, msg: string) => {
    try { const v = await api(path, body); setV(v); setP(v.paper); setDirty(false); toast.success(msg); return true } catch (e: any) { toast.error(e.message); return false }
  }
  const save = () => call(`/api/v/course/${cid}/case`, P, "Case paper saved")
  const accept = async () => { if (await call(`/api/v/course/${cid}/case/accept`, { paper: P, by: V.vaidya }, "Case paper accepted and locked")) setConfirmOpen(false) }

  // Field helpers. Read-only text once accepted, so the printed paper looks like the hospital form.
  const F = ({ s, f, label, className, wide }: { s: string; f: string; label: string; className?: string; wide?: boolean }) => (
    <label className={cn("flex min-w-0 flex-col gap-1", wide && "sm:col-span-2", className)}>
      <span className="text-xs font-semibold text-muted-foreground">{label}</span>
      <Input disabled={locked} value={P[s][f] || ""} onChange={e => set(s, f, e.target.value)} className="disabled:opacity-100" />
    </label>
  )
  const T = ({ s, f, label }: { s: string; f: string; label: string }) => (
    <label className="flex flex-col gap-1 sm:col-span-full">
      <span className="text-xs font-semibold text-muted-foreground">{label}</span>
      <Textarea disabled={locked} value={P[s][f] || ""} onChange={e => set(s, f, e.target.value)} className="disabled:opacity-100" />
    </label>
  )
  const C = ({ s, f, label, opts }: { s: string; f: string; label: string; opts: string[] }) => (
    <div className="flex flex-col gap-1">
      <span className="text-xs font-semibold text-muted-foreground">{label}</span>
      <div className="flex flex-wrap gap-1">{opts.map(o => (
        <button key={o} type="button" disabled={locked} onClick={() => set(s, f, P[s][f] === o ? "" : o)}
          className={cn("rounded-lg border px-2.5 py-1 text-sm capitalize transition-colors", P[s][f]?.toLowerCase() === o.toLowerCase() ? "border-foreground bg-foreground text-background" : "text-muted-foreground hover:border-foreground/40", locked && "cursor-default")}>{o}</button>))}</div>
    </div>
  )

  const diet = V.diet, grade = P.pradhana.shuddhi || diet.selected
  const key = (s: any) => `${s.date}|${s.time}`
  const by: Record<string, Record<string, any>> = Object.fromEntries(GRADES.map(([g]) => [g, Object.fromEntries(diet[g].slots.map((s: any) => [key(s), s]))]))
  const rows = diet.pravara.slots
  const day0 = rows[0] ? new Date(rows[0].date).getTime() : 0
  const dayOf = (s: any) => Math.round((new Date(s.date).getTime() - day0) / 86400000) + 1

  return (
    <div className="min-h-dvh pb-28 print:pb-0">
      <div className="print:hidden"><TopBar letter="V" title="Case paper" sub={`${P.demographics.name || "Patient"} · Panchakarma long case history`} /></div>
      <div className="mx-auto flex max-w-5xl flex-col gap-4 px-4 py-6 sm:px-6 print:max-w-none print:gap-2 print:p-0">
        <div className="flex flex-wrap items-center gap-3 print:hidden">
          <Button variant="ghost" size="sm" render={<Link to={`/console?c=${cid}`} />}><ArrowLeft />Console</Button>
          <div className="flex-1" />
          <Button variant="outline" size="sm" onClick={() => window.print()}><Printer />Print</Button>
        </div>

        <header className="text-center">
          <div className="text-xl font-bold tracking-tight uppercase sm:text-2xl">{V.clinic || "Ayurveda Panchakarma Hospital & Research Centre"}</div>
          <div className="text-sm font-semibold tracking-wide text-muted-foreground uppercase">Panchakarma long case history & examination record</div>
        </header>

        {locked ? (
          <div className="flex flex-wrap items-center gap-3 rounded-2xl border border-brand/30 bg-brand/5 p-4 print:rounded-none">
            <CheckCircle2 className="size-6 flex-none text-brand" />
            <div className="flex-1"><div className="font-bold text-brand">Accepted by {P.accepted_by}</div><div className="text-sm text-muted-foreground">{fmtTime(P.accepted_at)} · locked, reopen to change</div></div>
            <Button variant="outline" size="sm" className="print:hidden" onClick={() => confirm("Reopen this case paper for changes? It will need to be accepted again.") && call(`/api/v/course/${cid}/case/reopen`, {}, "Reopened for changes")}><LockOpen />Reopen</Button>
          </div>
        ) : (
          <div className="flex flex-wrap items-center gap-2 text-sm text-muted-foreground print:hidden">
            <Badge variant="outline">Draft</Badge>Fields the app already knows are filled in from the course. Check them, complete the rest, then accept.
          </div>
        )}

        <div className="grid gap-3 rounded-2xl border bg-card p-5 sm:grid-cols-5 print:rounded-none">
          {F({ s: "header", f: "reg_no", label: "Reg. No." })}{F({ s: "header", f: "opd_ipd_no", label: "OPD / IPD No." })}
          {F({ s: "header", f: "admission_date", label: "Date of admission" })}{F({ s: "header", f: "discharge_date", label: "Discharge" })}{F({ s: "header", f: "bed_no", label: "Bed No." })}
        </div>

        <Section n={1} title="Patient demographics & clinical history">
          <div className="grid gap-3 sm:grid-cols-4">
            {F({ s: "demographics", f: "name", label: "Patient name", wide: true })}{F({ s: "demographics", f: "age", label: "Age" })}
            {C({ s: "demographics", f: "sex", label: "Sex", opts: V.choices.sex })}
            {F({ s: "demographics", f: "contact", label: "Contact" })}{F({ s: "demographics", f: "address", label: "Address", wide: true })}{F({ s: "demographics", f: "occupation", label: "Occupation" })}
            {T({ s: "demographics", f: "chief_complaints", label: "Chief complaints (Pradhana Vedana)" })}
            {T({ s: "demographics", f: "history", label: "History of present illness (Rugna Itihasa)" })}
            {F({ s: "demographics", f: "prakriti", label: "Prakriti (Vata / Pitta / Kapha / Dwandvaja)", wide: true })}
            {C({ s: "demographics", f: "koshtha", label: "Koshtha", opts: V.choices.koshtha })}
            <div className="sm:col-span-full">{C({ s: "demographics", f: "agni", label: "Agni", opts: V.choices.agni })}</div>
          </div>
        </Section>

        <Section n={2} title="Ashtavidha & Dashavidha pariksha">
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            {[["nadi", "Nadi"], ["mala", "Mala"], ["mutra", "Mutra"], ["jihva", "Jihva"], ["shabda", "Shabda"], ["sparsha", "Sparsha"], ["drik", "Drik"], ["akriti", "Akriti"]].map(([f, l]) => <div key={f} className="contents">{F({ s: "pariksha", f, label: l })}</div>)}
          </div>
        </Section>

        <Section n={3} title="Snehana / Swedana · day-wise Purva Karma chart">
          <div className="overflow-x-auto">
            <table className="w-full min-w-[760px] border-collapse text-sm">
              <thead><tr className="text-left text-xs text-muted-foreground">{["Day", "Date", "Medicine / Sneha taila / Ghrita", "Dose (ml)", "Time", "Jeerna lakshana / digestion time", "Swedana type", "Physician / nurse sign"].map(h => <th key={h} className="border-b p-1.5 font-semibold">{h}</th>)}</tr></thead>
              <tbody>{P.purva.map((r: any, i: number) => (
                <tr key={i} className="border-b last:border-0">
                  <td className="num p-1.5 font-bold">Day {r.day}</td>
                  {["date", "medicine", "dose_ml", "time", "jeerna", "swedana", "sign"].map(f => (
                    <td key={f} className="p-1"><Input disabled={locked} value={r[f] || ""} onChange={e => setRow(i, f, e.target.value)} className={cn("h-8 disabled:opacity-100", f === "dose_ml" || f === "time" ? "w-20" : "")} /></td>))}
                </tr>))}</tbody>
            </table>
          </div>
        </Section>

        <Section n={4} title="Pradhana karma · Vamana / Virechana / Basti assessment">
          <div className="grid gap-3 sm:grid-cols-4">
            {F({ s: "pradhana", f: "date", label: "Date" })}{F({ s: "pradhana", f: "akantha_pana", label: "Akantha pana" })}
            {F({ s: "pradhana", f: "yoga", label: "Vamana yoga medicine" })}{F({ s: "pradhana", f: "dose", label: "Dose" })}
            {F({ s: "pradhana", f: "vegas", label: "Vega count (total vegas)" })}{F({ s: "pradhana", f: "upavegas", label: "Upavegas" })}
            <div className="sm:col-span-2">{C({ s: "pradhana", f: "antiki", label: "Antiki (anta lakshana)", opts: V.choices.antiki })}</div>
            {F({ s: "pradhana", f: "input_ml", label: "Quantity input (ml)" })}{F({ s: "pradhana", f: "output_ml", label: "Quantity output (ml)" })}
            {F({ s: "pradhana", f: "quality", label: "Quality / observations", wide: true })}
            {T({ s: "pradhana", f: "complications", label: "Complications / Vyapat (if any)" })}
          </div>
        </Section>

        <Section n={5} title="Paschat karma · Sansarjan krama (post-procedure diet)">
          <div className="mb-3 flex flex-wrap items-center gap-2">
            <span className="text-xs font-semibold text-muted-foreground">Shuddhi grade</span>
            {GRADES.map(([g, l, sub]) => (
              <button key={g} type="button" disabled={locked} onClick={() => set("pradhana", "shuddhi", grade === g ? "" : g)}
                className={cn("rounded-xl border px-3 py-1.5 text-left text-sm", grade === g ? "border-foreground bg-foreground text-background" : "hover:border-foreground/40", locked && "cursor-default")}>
                <div className="font-semibold">{l}</div><div className={cn("text-xs", grade === g ? "opacity-80" : "text-muted-foreground")}>{sub}</div></button>))}
          </div>
          <div className="overflow-x-auto">
            <table className="w-full min-w-[760px] border-collapse text-sm">
              <thead><tr className="text-left text-xs text-muted-foreground">{["Day", "Meal", ...GRADES.map(([, l]) => l), "Instructions / pathya / remarks"].map(h => <th key={h} className="border-b p-1.5 font-semibold">{h}</th>)}</tr></thead>
              <tbody>{rows.map((s: any) => (
                <tr key={s.n} className="border-b last:border-0">
                  <td className="num p-1.5 font-bold">Day {dayOf(s)}</td>
                  <td className="p-1.5 capitalize">{s.time}</td>
                  {GRADES.map(([g]) => { const m = by[g][key(s)]
                    return <td key={g} className={cn("p-1.5", grade === g && "bg-brand/8 font-semibold")}>{m ? <><span className="num text-muted-foreground">Meal {m.n} · </span>{m.en}</> : <span className="text-muted-foreground">Normal diet</span>}</td> })}
                  <td className="p-1"><Input disabled={locked} value={P.diet_remarks?.[s.n] || ""} onChange={e => setRemark(s.n, e.target.value)} className="h-8 disabled:opacity-100" /></td>
                </tr>))}</tbody>
            </table>
          </div>
          <p className="mt-2 text-xs text-muted-foreground">{diet.pravara.note} The Saathi app sends the selected plan to the patient once the grade is set in the Console.</p>
        </Section>

        <Section n={6} title="Discharge summary & advice">
          <div className="grid gap-3 sm:grid-cols-4">
            {T({ s: "discharge", f: "pathya", label: "Pathya (do's)" })}{T({ s: "discharge", f: "apathya", label: "Apathya (don'ts)" })}
            {F({ s: "discharge", f: "follow_up", label: "Follow-up date" })}{F({ s: "discharge", f: "medicines", label: "Medicines prescribed", className: "sm:col-span-3" })}
          </div>
        </Section>

        <div className="hidden grid-cols-2 gap-10 pt-10 text-sm print:grid">
          <div className="border-t pt-1">Patient / relative signature</div>
          <div className="border-t pt-1 text-right">Panchakarma consultant: {locked ? `${P.accepted_by}, accepted ${fmtTime(P.accepted_at)}` : ""}</div>
        </div>
      </div>

      {!locked && (
        <div className="fixed inset-x-0 bottom-0 z-20 border-t bg-background/90 backdrop-blur print:hidden">
          <div className="mx-auto flex max-w-5xl flex-wrap items-center gap-3 px-4 py-3 sm:px-6">
            <span className="flex-1 text-sm text-muted-foreground">{dirty ? "Unsaved changes" : P.saved_at ? `Draft saved ${fmtTime(P.saved_at)}` : "Not saved yet"}</span>
            <Button variant="outline" size="lg" onClick={save} disabled={!dirty}><Save />Save draft</Button>
            <Button size="lg" className="px-6" onClick={() => setConfirmOpen(true)}><CheckCircle2 />Accept case paper</Button>
          </div>
        </div>
      )}

      <Dialog open={confirmOpen} onOpenChange={setConfirmOpen}>
        <DialogContent className="max-w-md">
          <DialogHeader><DialogTitle className="text-xl font-bold">Accept this case paper?</DialogTitle>
            <DialogDescription>You confirm the history, examination and procedure record for {P.demographics.name}. It is saved and locked under your name, {V.vaidya}. You can reopen it later if something needs correcting.</DialogDescription></DialogHeader>
          <div className="flex justify-end gap-2"><Button variant="outline" onClick={() => setConfirmOpen(false)}>Cancel</Button><Button onClick={accept}><CheckCircle2 />Accept</Button></div>
        </DialogContent>
      </Dialog>
    </div>
  )
}

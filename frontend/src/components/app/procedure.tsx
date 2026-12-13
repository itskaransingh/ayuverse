// Procedure log for the clinic nurse (Vamana or Virechana day). Built from the practitioner review, 6 Dec 2026:
// every vega numbered with time and type, timed BP and pulse readings, the drug given, start and end, and a note for the doctor.
import { useState } from "react"
import { Activity, Droplets, Flag, NotebookPen, Pill, Play, Plus, Square, Trash2 } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Checkbox } from "@/components/ui/checkbox"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Textarea } from "@/components/ui/textarea"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Eyebrow, VerseRef } from "@/components/app/bits"
import { cn } from "@/lib/utils"

const nowHM = () => new Date().toTimeString().slice(0, 5)
const KINDS = [["vega", "Vega", Droplets], ["bp", "BP / pulse", Activity], ["drug", "Drug given", Pill], ["start", "Started", Play], ["end", "Ended", Square], ["note", "Note", NotebookPen]] as const
const minsSince = (hm?: string) => { if (!hm) return null; const [h, m] = hm.split(":").map(Number); const n = new Date(); return n.getHours() * 60 + n.getMinutes() - (h * 60 + m) }

export function ProcedureLog({ D, act }: { D: any; act: (path: string, body: any, msg?: string) => Promise<void> }) {
  const cid = D.course.id, log = D.log || { entries: [], status: "open", vegas: 0 }, open = log.status !== "saved"
  const types: any[] = D.vega_types || []
  const label = (k: string) => types.find(t => t.key === k)?.label || k
  const [kind, setKind] = useState<string>("vega")
  const [time, setTime] = useState(nowHM())
  const [f, setF] = useState<Record<string, any>>({ vtype: types[0]?.key })
  const [sum, setSum] = useState<Record<string, string>>({ antiki: D.course.procedure === "virechana" ? "Kaphanta" : "Pittanta", complications: "None" })
  const bps = log.entries.filter((e: any) => e.type === "bp"), lastBp = bps[bps.length - 1]
  const started = log.entries.some((e: any) => e.type === "start"), ended = log.entries.some((e: any) => e.type === "end")
  const since = minsSince(lastBp?.time)
  const bpDue = open && started && !ended && (since === null || since >= (D.bp_reminder_min || 15))
  const add = async () => {
    const body: any = { type: kind, time }
    if (kind === "vega") Object.assign(body, { vtype: f.vtype, blood: !!f.blood, note: f.vnote })
    if (kind === "bp") Object.assign(body, { sys: f.sys, dia: f.dia, pulse: f.pulse })
    if (kind === "drug") Object.assign(body, { name: f.drug, qty: f.qty })
    if (kind === "note") Object.assign(body, { text: f.text })
    await act(`/api/v/course/${cid}/log`, body, kind === "vega" ? `Vega ${log.vegas + 1} logged` : "Added")
    setF({ vtype: f.vtype }); setTime(nowHM())
  }
  const canAdd = kind === "vega" ? !!f.vtype : kind === "bp" ? f.sys && f.dia : kind === "drug" ? !!f.drug : kind === "note" ? !!f.text : true
  const detail = (e: any) => e.type === "vega" ? <span>{label(e.vtype)}{e.blood && <b className="ml-2 text-destructive">Blood seen</b>}{e.note && <span className="text-muted-foreground"> · {e.note}</span>}</span>
    : e.type === "bp" ? <span className="num">{e.sys}/{e.dia} mmHg{e.pulse && ` · pulse ${e.pulse}`}</span>
    : e.type === "drug" ? <span>{e.name}{e.qty && <span className="text-muted-foreground"> · {e.qty}</span>}</span>
    : e.type === "note" ? e.text : e.type === "start" ? "Procedure started" : "Procedure ended"
  const ref = D.vega_reference
  return (
    <div className="flex flex-col gap-4">
      <div className="grid gap-px overflow-hidden rounded-xl border bg-border sm:grid-cols-3">
        <div className="bg-card p-4"><Eyebrow>Vegas</Eyebrow><div className="num mt-1 text-4xl font-bold tracking-tight">{log.vegas || 0}</div>
          {ref && <div className="text-xs text-muted-foreground">Reference: avara {ref.avara} · madhyama {ref.madhyama} · pravara {ref.pravara}</div>}</div>
        <div className={cn("bg-card p-4", bpDue && "bg-warn-soft")}><Eyebrow>Last BP / pulse</Eyebrow>
          <div className="num mt-1 text-2xl font-bold">{lastBp ? `${lastBp.sys}/${lastBp.dia}` : "–"}{lastBp?.pulse && <span className="text-base font-semibold text-muted-foreground"> · {lastBp.pulse}</span>}</div>
          <div className={cn("text-xs", bpDue ? "font-semibold text-warn" : "text-muted-foreground")}>{lastBp ? `at ${lastBp.time}${since !== null && since >= 0 ? `, ${since} min ago` : ""}` : "No reading yet"}{bpDue && " · reading due"}</div></div>
        <div className="bg-card p-4"><Eyebrow>Drug given</Eyebrow><div className="mt-1 text-sm font-semibold">{log.entries.filter((e: any) => e.type === "drug").map((e: any) => `${e.time} ${e.name}`).join(", ") || "–"}</div></div>
      </div>

      {open && (
        <div className="rounded-xl border p-3">
          <div className="flex flex-wrap gap-1.5">{KINDS.map(([k, l, Icon]) => (
            <Button key={k} size="sm" variant={kind === k ? "default" : "outline"} onClick={() => setKind(k)}><Icon />{k === "vega" ? `Vega ${log.vegas + 1}` : l}</Button>))}</div>
          <div className="mt-3 flex flex-wrap items-end gap-2">
            <div className="grid gap-1"><Label className="text-xs">Time</Label><Input type="time" className="h-10 w-36" value={time} onChange={e => setTime(e.target.value)} /></div>
            {kind === "vega" && <>
              <div className="order-first grid w-full gap-1"><Label className="text-xs">Type of vega</Label>
                <div className="flex flex-wrap gap-1">{types.map(t => <Button key={t.key} size="sm" variant={f.vtype === t.key ? "secondary" : "ghost"} className={cn("h-10 border", f.vtype === t.key && "border-foreground")} onClick={() => setF({ ...f, vtype: t.key })}>{t.label}</Button>)}</div></div>
              <div className="grid gap-1"><Label className="text-xs">Note</Label><Input className="h-10 min-w-48 flex-1" placeholder="Optional" value={f.vnote || ""} onChange={e => setF({ ...f, vnote: e.target.value })} /></div>
              <Label className="flex h-10 items-center gap-2 text-sm font-normal"><Checkbox checked={!!f.blood} onCheckedChange={v => setF({ ...f, blood: !!v })} />Blood seen</Label>
            </>}
            {kind === "bp" && <>
              <div className="grid gap-1"><Label className="text-xs">Systolic</Label><Input inputMode="numeric" className="h-10 w-20" value={f.sys || ""} onChange={e => setF({ ...f, sys: e.target.value })} /></div>
              <div className="grid gap-1"><Label className="text-xs">Diastolic</Label><Input inputMode="numeric" className="h-10 w-20" value={f.dia || ""} onChange={e => setF({ ...f, dia: e.target.value })} /></div>
              <div className="grid gap-1"><Label className="text-xs">Pulse</Label><Input inputMode="numeric" className="h-10 w-20" value={f.pulse || ""} onChange={e => setF({ ...f, pulse: e.target.value })} /></div>
            </>}
            {kind === "drug" && <>
              <div className="grid flex-1 gap-1"><Label className="text-xs">Drug or dravya given</Label><Input className="h-10" placeholder="e.g. Madanaphala yoga, or milk for ākaṇṭha pāna" value={f.drug || ""} onChange={e => setF({ ...f, drug: e.target.value })} /></div>
              <div className="grid gap-1"><Label className="text-xs">Quantity</Label><Input className="h-10 w-32" value={f.qty || ""} onChange={e => setF({ ...f, qty: e.target.value })} /></div>
            </>}
            {kind === "note" && <div className="grid flex-1 gap-1"><Label className="text-xs">Note</Label><Input className="h-10" value={f.text || ""} onChange={e => setF({ ...f, text: e.target.value })} /></div>}
            <Button className="h-10" disabled={!canAdd} onClick={add}><Plus />Add</Button>
          </div>
        </div>
      )}

      <Table>
        <TableHeader><TableRow><TableHead className="w-16">Time</TableHead><TableHead className="w-28">Entry</TableHead><TableHead>Details</TableHead>{open && <TableHead className="w-10" />}</TableRow></TableHeader>
        <TableBody>{log.entries.length ? log.entries.map((e: any, i: number) => (
          <TableRow key={i} className={cn(e.type === "vega" && "bg-brand-soft/40", e.blood && "bg-destructive/8")}>
            <TableCell className="num font-semibold">{e.time}</TableCell>
            <TableCell className="font-semibold">{e.type === "vega" ? `Vega ${e.n}` : KINDS.find(k => k[0] === e.type)?.[1]}</TableCell>
            <TableCell className="whitespace-normal">{detail(e)}</TableCell>
            {open && <TableCell><Button size="icon-sm" variant="ghost" aria-label="Remove" onClick={() => act(`/api/v/course/${cid}/log/remove`, { i })}><Trash2 /></Button></TableCell>}
          </TableRow>)) : <TableRow><TableCell colSpan={4} className="text-muted-foreground">Nothing logged yet. Start with the BP before the drug.</TableCell></TableRow>}</TableBody>
      </Table>

      {open ? (
        <div className="grid gap-3 rounded-xl bg-muted/40 p-4">
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
            {[["antiki", "Antiki (end point)"], ["input_ml", "Input (ml)"], ["output_ml", "Output (ml)"], ["complications", "Complications"]].map(([k, l]) => (
              <div key={k} className="grid gap-1"><Label className="text-xs">{l}</Label><Input className="h-10 bg-background" inputMode={k.endsWith("ml") ? "numeric" : undefined} value={sum[k] || ""} onChange={e => setSum({ ...sum, [k]: e.target.value })} /></div>))}
          </div>
          <div className="grid gap-1"><Label className="text-xs">Special note for the doctor</Label><Textarea className="min-h-20 bg-background" placeholder="Anything the Vaidya should know" value={sum.doctor_note || ""} onChange={e => setSum({ ...sum, doctor_note: e.target.value })} /></div>
          <p className="text-xs text-muted-foreground">Emergency drugs are not suggested here. The clinic follows its own protocol.</p>
          <Button size="lg" disabled={!log.entries.length} onClick={() => act(`/api/v/course/${cid}/log/save`, { ...sum, by: "Nurse" }, "Record saved. The Vaidya can grade now.")}><Flag />Save record</Button>
        </div>
      ) : (
        <div className="grid gap-3 rounded-xl bg-muted/40 p-4">
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">{[["Antiki", log.antiki], ["Input", `${log.input_ml || 0} ml`], ["Output", `${log.output_ml || 0} ml`], ["Complications", log.complications]].map(([k, v]) => <div key={k}><div className="text-xs text-muted-foreground">{k}</div><div className="font-bold">{v}</div></div>)}</div>
          {log.doctor_note && <div className="rounded-lg bg-warn-soft px-3 py-2 text-sm text-warn"><b>Note for the doctor:</b> {log.doctor_note}</div>}
          <div className="flex items-center gap-2 text-xs text-muted-foreground">Saved by {log.by} · {log.saved_at?.slice(11, 16)}{!D.course.grade && <Button size="xs" variant="outline" onClick={() => act(`/api/v/course/${cid}/log/reopen`, {})}>Reopen</Button>}</div>
        </div>
      )}
      {ref && <VerseRef v={ref.verse} className="mt-0" />}
    </div>
  )
}

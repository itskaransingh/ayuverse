import { useCallback, useEffect, useState } from "react"
import { FileJson } from "lucide-react"
import { toast } from "sonner"
import { TopBar } from "@/components/app/TopBar"
import { Eyebrow, Stat } from "@/components/app/bits"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Card, CardContent } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table"
import { Sheet, SheetContent, SheetDescription, SheetHeader, SheetTitle } from "@/components/ui/sheet"
import { api } from "@/lib/api"

export default function Pramana() {
  const [s, setS] = useState<any>(null), [fhir, setFhir] = useState<any>(null), [out, setOut] = useState<Record<string, string>>({})
  const load = useCallback(async () => setS(await api("/api/pramana/summary")), [])
  useEffect(() => { load() }, [load])
  if (!s) return null
  return (
    <div className="min-h-dvh">
      <TopBar letter="P" title="Pramana" sub="Anonymised course records · FHIR export · adverse-reaction drafts · research consent only" />
      <main className="mx-auto flex max-w-7xl flex-col gap-6 px-4 py-6 sm:px-6">
        <h1 className="text-3xl font-bold tracking-tight">Evidence from every course</h1>
        <div className="grid gap-4 sm:grid-cols-3"><Stat value={s.courses} label="Courses" /><Stat value={s.on_time_pct != null ? `${s.on_time_pct}%` : null} label="Doses taken 5 to 8 am" /><Stat value={s.median_samyak_day} label="Median day of samyak snigdha" /></div>
        <Card className="gap-0 rounded-2xl py-0 shadow-none"><CardContent className="p-5">
          <Eyebrow className="mb-3">Course records</Eyebrow>
          <Table><TableHeader><TableRow>{["Record", "Age/sex", "Diagnosis", "Procedure", "Doses (ml)", "Samyak", "Grade", ""].map(h => <TableHead key={h}>{h}</TableHead>)}</TableRow></TableHeader>
            <TableBody>{s.rows.map((r: any) => (
              <TableRow key={r.course_id}><TableCell className="font-mono font-semibold">{r.patient}</TableCell><TableCell>{r.age}{r.sex}</TableCell><TableCell>{r.diagnosis.map((d: any) => d.display).join("; ")}</TableCell><TableCell className="capitalize">{r.procedure} <span className="text-muted-foreground">({r.phase})</span></TableCell>
                <TableCell className="num">{r.doses.map((d: any) => d.ml).join(" → ") || "–"}</TableCell><TableCell>{r.samyak_day ?? "–"}</TableCell><TableCell className="capitalize">{r.grade ?? "–"}</TableCell>
                <TableCell className="text-right">{r.adr && <Badge variant="destructive" className="mr-2">ADR</Badge>}{r.research_consent ? <Button size="sm" variant="outline" onClick={async () => setFhir(await api(`/api/pramana/fhir/${r.course_id}`))}><FileJson />FHIR</Button> : <span className="text-xs text-muted-foreground">no consent</span>}</TableCell></TableRow>))}</TableBody></Table>
        </CardContent></Card>
        <div><Eyebrow className="mb-3">Adverse reaction drafts · the Vaidya reviews before anything is sent</Eyebrow>
          <div className="grid gap-4 md:grid-cols-2">{s.adrs.map((a: any) => (
            <Card key={a.id} className="gap-0 rounded-2xl py-0 shadow-none"><CardContent className="flex flex-col gap-3 p-5">
              <div className="flex items-center gap-2"><b className="flex-1">{a.therapy}</b><Badge variant={a.status === "reviewed" ? "default" : "secondary"} className="capitalize">{a.status}</Badge></div>
              <div className="text-sm"><span className="text-muted-foreground">Reported: </span>{a.reported}</div>
              <div className="text-sm"><span className="text-muted-foreground">Action: </span>{a.action}</div>
              <Input placeholder="Outcome, e.g. recovered in 2 days" defaultValue={a.outcome || ""} onChange={e => setOut({ ...out, [a.id]: e.target.value })} />
              <Button onClick={async () => { await api(`/api/pramana/adr/${a.id}`, { status: "reviewed", outcome: out[a.id] ?? a.outcome }); toast.success("Marked reviewed"); load() }}>Mark reviewed by Vaidya</Button>
              <p className="text-xs text-muted-foreground">Fields follow Ayush pharmacovigilance reporting. Nothing is submitted automatically.</p>
            </CardContent></Card>))}</div></div>
      </main>
      <Sheet open={!!fhir} onOpenChange={() => setFhir(null)}>
        <SheetContent className="sm:max-w-xl"><SheetHeader><SheetTitle>FHIR R4 bundle</SheetTitle><SheetDescription>Anonymised · NAMASTE and ICD-11 codes</SheetDescription></SheetHeader>
          <pre className="mx-4 mb-4 flex-1 overflow-auto rounded-xl bg-muted p-4 font-mono text-xs">{JSON.stringify(fhir, null, 2)}</pre></SheetContent>
      </Sheet>
    </div>
  )
}

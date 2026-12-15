import { useEffect, useState } from "react"
import { Link } from "react-router-dom"
import { ArrowUpRight, RotateCcw } from "lucide-react"
import { toast } from "sonner"
import { Logo } from "@/components/app/bits"
import { Button } from "@/components/ui/button"
import { api } from "@/lib/api"

const CARDS = [
  ["/patient?t=ramesh-demo", "Saathi · patient app", "Ramesh, Snehapana day 5", "Dose, digestion timer, evening check-in, I feel unwell"],
  ["/patient?t=anil-demo", "Saathi · patient app", "Anil, recovery after Vamana", "Meal plan, recipes, meal photo, care countdown, in Hindi"],
  ["/console", "Vaidya Console", "Patients, alerts, doses", "Readiness signs, dose ladder, eligibility, nurse form, grading"],
  ["/granth", "Granth", "Cited answers with the verse", "Safety rules first, abstains when the texts are silent"],
  ["/pramana", "Pramana", "Course records and FHIR", "Anonymised, consent-gated, adverse-reaction drafts"],
]

export default function Home() {
  const [h, setH] = useState<any>(null)
  useEffect(() => { api("/api/health").then(setH).catch(() => {}) }, [])
  return (
    <div className="mx-auto flex min-h-dvh max-w-6xl flex-col px-4 py-8 sm:px-6 sm:py-14">
      <div className="flex items-center gap-3"><Logo /><span className="font-bold tracking-tight">AYUVERSE</span><span className="text-sm text-muted-foreground">· Team Vajra</span></div>
      <h1 className="mt-12 max-w-3xl text-5xl leading-[1.05] font-bold tracking-tighter sm:text-7xl">A personal nurse for Panchakarma, <span className="text-brand">grounded in the classics.</span></h1>
      <p className="mt-6 max-w-2xl text-lg text-muted-foreground">AYUVERSE Shodhana guides a patient through Snehapana, Vamana and the recovery diet. Every instruction cites its verse. The Vaidya sets every dose.</p>
      <div className="mt-12 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {CARDS.map(([to, eyebrow, title, sub]) => (
          <Link key={to} to={to} className="group flex flex-col rounded-2xl border bg-card p-5 transition-all hover:-translate-y-0.5 hover:border-foreground/40">
            <div className="flex items-center justify-between text-[11px] font-bold tracking-[0.08em] text-muted-foreground uppercase">{eyebrow}<ArrowUpRight className="size-4 transition-transform group-hover:translate-x-0.5 group-hover:-translate-y-0.5" /></div>
            <div className="mt-6 text-xl font-bold tracking-tight">{title}</div><div className="mt-1 text-sm text-muted-foreground">{sub}</div>
          </Link>
        ))}
        <div className="flex flex-col justify-between rounded-2xl border border-dashed p-5">
          <div className="text-sm text-muted-foreground">Demo data only. All patients are made up.<div className="num mt-1 font-semibold text-foreground">{h ? `${h.verses.toLocaleString()} verses · AyurParam ${h.model ? "connected" : "offline"}` : "…"}</div></div>
          <Button variant="outline" className="mt-4 self-start" onClick={async () => { await api("/api/demo/reset", {}); toast.success("Demo data reset") }}><RotateCcw />Reset demo</Button>
        </div>
      </div>
    </div>
  )
}

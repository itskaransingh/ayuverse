import { useState, type ReactNode } from "react"
import { BookOpenText, ChevronDown, Volume2 } from "lucide-react"
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/components/ui/collapsible"
import { Button } from "@/components/ui/button"
import { cn } from "@/lib/utils"
import { speak } from "@/lib/api"

export type Verse = { id: string; cite?: string; devanagari?: string; iast?: string; gist?: string | null; curated?: boolean }

/** A classical source, collapsed to its citation; opens to the Devanagari verse, transliteration and meaning. */
export function VerseRef({ v, open = false, className }: { v?: Verse; open?: boolean; className?: string }) {
  const [o, setO] = useState(open)
  if (!v?.cite) return null
  return (
    <Collapsible open={o} onOpenChange={setO} className={cn("mt-2", className)}>
      <CollapsibleTrigger className="inline-flex items-center gap-1.5 rounded-full border border-saffron/40 bg-warn-soft px-2.5 py-1 text-xs font-semibold text-warn transition-colors hover:bg-saffron/20">
        <BookOpenText className="size-3.5" />{v.cite}<ChevronDown className={cn("size-3.5 transition-transform", o && "rotate-180")} />
      </CollapsibleTrigger>
      <CollapsibleContent>
        <VerseBody v={v} className="mt-2" />
      </CollapsibleContent>
    </Collapsible>
  )
}

export function VerseBody({ v, className, n }: { v: Verse; className?: string; n?: number }) {
  return (
    <div className={cn("rounded-xl border-l-4 border-saffron bg-warn-soft/60 px-4 py-3", className)}>
      <div className="flex items-center gap-2 text-xs font-bold tracking-wide text-warn uppercase">
        {n !== undefined && <span className="flex size-5 items-center justify-center rounded-full bg-warn text-[11px] text-white">{n}</span>}
        {v.cite}{v.curated === false && <span className="font-medium normal-case opacity-70">· full-text match</span>}
      </div>
      <p className="deva mt-1.5 text-[15px] leading-relaxed text-foreground">{v.devanagari}</p>
      <p className="mt-1 text-xs text-muted-foreground italic">{v.iast}</p>
      {v.gist && <p className="mt-2 text-sm text-foreground/80"><span className="font-semibold">Meaning: </span>{v.gist}</p>}
    </div>
  )
}

export function Speak({ text, lang = "en", className }: { text: string; lang?: string; className?: string }) {
  return (
    <Button variant="ghost" size="xs" className={cn("-ml-2 self-start text-brand", className)} onClick={() => speak(text, lang)}>
      <Volume2 />{lang === "hi" ? "सुनें" : lang === "mr" ? "ऐका" : "Read aloud"}
    </Button>
  )
}

export function Eyebrow({ children, className }: { children: ReactNode; className?: string }) {
  return <div className={cn("text-[11px] font-bold tracking-[0.08em] text-muted-foreground uppercase", className)}>{children}</div>
}

export function Logo({ letter = "A", className }: { letter?: string; className?: string }) {
  return <div className={cn("flex size-9 flex-none items-center justify-center rounded-xl bg-brand text-base font-bold text-saffron", className)}>{letter}</div>
}

export function Stat({ value, label }: { value: ReactNode; label: string }) {
  return (
    <div className="rounded-2xl border bg-card p-5">
      <div className="num text-4xl font-bold tracking-tight">{value ?? "–"}</div>
      <div className="mt-1 text-sm text-muted-foreground">{label}</div>
    </div>
  )
}

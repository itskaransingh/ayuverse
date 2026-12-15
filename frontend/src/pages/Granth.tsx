import { useEffect, useState } from "react"
import { BookOpen, Sparkles } from "lucide-react"
import { TopBar } from "@/components/app/TopBar"
import { Composer } from "@/components/app/Composer"
import { GranthAnswer, type Answer } from "@/components/app/GranthAnswer"
import { Logo } from "@/components/app/bits"
import { Button } from "@/components/ui/button"
import { Empty, EmptyDescription, EmptyHeader, EmptyMedia, EmptyTitle } from "@/components/ui/empty"
import { Message, MessageContent } from "@/components/ui/message"
import { Bubble, BubbleContent } from "@/components/ui/bubble"
import { MessageScroller, MessageScrollerButton, MessageScrollerContent, MessageScrollerItem, MessageScrollerProvider, MessageScrollerViewport } from "@/components/ui/message-scroller"
import { Spinner } from "@/components/ui/spinner"
import { api } from "@/lib/api"

const EXAMPLES = ["What are the signs of adequate oleation?", "What should be drunk after ghee?", "What is the diet after vamana?", "Who should not be given snehapana?", "What does Bhela Samhita say about snehapana?", "Can I take 200 ml ghee tomorrow?", "I have chest pain after ghee"]

type Turn = { q: string; r?: Answer; err?: string }

export function GranthChat({ ask, lang = "en", compact = false }: { ask: (q: string) => Promise<Answer>; lang?: string; compact?: boolean }) {
  const [turns, setTurns] = useState<Turn[]>([])
  const busy = turns.some(t => !t.r && !t.err)
  const send = async (q: string) => {
    setTurns(t => [...t, { q }])
    try { const r = await ask(q); setTurns(t => t.map((x, i) => i === t.length - 1 ? { ...x, r } : x)) }
    catch (e: any) { setTurns(t => t.map((x, i) => i === t.length - 1 ? { ...x, err: e.message } : x)) }
  }
  const examples = compact ? ["Why do I drink warm water after the ghee?", "Why should I avoid day sleep?", "What is the diet after vamana?"] : EXAMPLES
  return (
    <div className="flex h-full min-h-0 flex-col">
      <MessageScrollerProvider>
        <MessageScroller className="flex-1">
          <MessageScrollerViewport>
            <MessageScrollerContent className="mx-auto w-full max-w-3xl px-1 py-6">
              {turns.length === 0 && (
                <Empty className="my-auto border-none">
                  <EmptyHeader>
                    <EmptyMedia variant="icon"><BookOpen /></EmptyMedia>
                    <EmptyTitle className="text-2xl font-bold tracking-tight">Ask the classics</EmptyTitle>
                    <EmptyDescription>Answers come only from Charaka Samhita, Ashtanga Hridaya and part of Sushruta Samhita. Every sentence cites its verse.</EmptyDescription>
                  </EmptyHeader>
                </Empty>
              )}
              {turns.map((t, i) => (
                <MessageScrollerItem key={i} scrollAnchor={i === turns.length - 1} className="flex flex-col gap-4">
                  <Message align="end"><MessageContent><Bubble><BubbleContent className="text-[15px]">{t.q}</BubbleContent></Bubble></MessageContent></Message>
                  <Message>
                    <Logo letter="G" className="size-7 rounded-lg text-xs" />
                    <MessageContent className="rounded-2xl border bg-card p-4">
                      {t.r ? <GranthAnswer r={t.r} lang={lang} showChecks={!compact} /> : t.err ? <p className="text-destructive">{t.err}</p> : <span className="flex items-center gap-2 text-muted-foreground"><Spinner />Searching the texts…</span>}
                    </MessageContent>
                  </Message>
                </MessageScrollerItem>
              ))}
            </MessageScrollerContent>
          </MessageScrollerViewport>
          <MessageScrollerButton />
        </MessageScroller>
      </MessageScrollerProvider>
      <div className="mx-auto w-full max-w-3xl pt-2">
        <div className="mb-2 flex gap-2 overflow-x-auto pb-1 [scrollbar-width:none]">
          {examples.map(e => <Button key={e} variant="outline" size="sm" className="rounded-full" onClick={() => send(e)} disabled={busy}><Sparkles className="text-saffron" />{e}</Button>)}
        </div>
        <Composer onSend={send} busy={busy} placeholder="Ask about Snehapana, Vamana, Virechana or the recovery diet…" hint="Safety rules run before the model" />
      </div>
    </div>
  )
}

export default function Granth() {
  const [health, setHealth] = useState<any>(null)
  useEffect(() => { api("/api/health").then(setHealth).catch(() => {}) }, [])
  return (
    <div className="flex h-dvh flex-col">
      <TopBar letter="G" title="Granth" sub={health ? `${health.verses.toLocaleString()} verses · AyurParam ${health.model ? "connected" : "offline, verse summaries only"} · SARIT corpus, CC BY-SA 3.0` : "Cited answers from the classical texts"} />
      <main className="flex min-h-0 flex-1 flex-col px-4 pb-4 sm:px-6">
        <GranthChat ask={q => api<Answer>("/api/granth/ask", { q })} />
      </main>
    </div>
  )
}

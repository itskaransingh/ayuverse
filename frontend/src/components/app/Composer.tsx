import { useState } from "react"
import { ArrowUp } from "lucide-react"
import { InputGroup, InputGroupAddon, InputGroupButton, InputGroupTextarea } from "@/components/ui/input-group"
import { Spinner } from "@/components/ui/spinner"

/** Prompt input in the AI Elements pattern: a textarea with a send button, Enter to send. */
export function Composer({ onSend, placeholder, busy, hint }: { onSend: (t: string) => void | Promise<void>; placeholder: string; busy?: boolean; hint?: string }) {
  const [v, setV] = useState("")
  const send = async () => { const t = v.trim(); if (!t || busy) return; setV(""); await onSend(t) }
  return (
    <InputGroup className="rounded-2xl bg-card shadow-sm">
      <InputGroupTextarea value={v} onChange={e => setV(e.target.value)} placeholder={placeholder} rows={1}
        className="max-h-40 min-h-12 bg-transparent text-[15px]" onKeyDown={e => { if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); send() } }} />
      <InputGroupAddon align="block-end" className="justify-between">
        <span className="text-xs text-muted-foreground">{hint}</span>
        <InputGroupButton size="icon-sm" variant="default" className="rounded-full" onClick={send} disabled={!v.trim() || busy} aria-label="Send">
          {busy ? <Spinner /> : <ArrowUp />}
        </InputGroupButton>
      </InputGroupAddon>
    </InputGroup>
  )
}

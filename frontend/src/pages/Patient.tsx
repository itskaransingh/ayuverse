import { useCallback, useEffect, useRef, useState, type ReactNode } from "react"
import { useSearchParams } from "react-router-dom"
import { AlertTriangle, BookOpen, Camera, Check, CheckCircle2, ChefHat, ClipboardList, Home, MessageCircle, Phone, Siren, Timer, X } from "lucide-react"
import { toast } from "sonner"
import { Button } from "@/components/ui/button"
import { Card, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Checkbox } from "@/components/ui/checkbox"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Progress } from "@/components/ui/progress"
import { Dialog, DialogContent, DialogDescription, DialogHeader, DialogTitle } from "@/components/ui/dialog"
import { Message, MessageContent, MessageFooter } from "@/components/ui/message"
import { Bubble, BubbleContent } from "@/components/ui/bubble"
import { Eyebrow, Logo, Speak, VerseRef } from "@/components/app/bits"
import { Composer } from "@/components/app/Composer"
import { GranthChat } from "@/pages/Granth"
import { AboutPanchakarma, ConsentForm, PhotoZoom } from "@/components/app/clinic"
import { api, fmtTime } from "@/lib/api"
import { cn } from "@/lib/utils"

const T: Record<string, Record<string, string>> = {
  en: { today: "Today", plan: "Plan", vaidya: "Vaidya", learn: "Learn", dose: "Today's dose", dinner: "Did last night's dinner digest?", dinnerHint: "Light body, clean burps", yes: "Yes", no: "No",
    take: "I've taken it", hungry: "I'm hungry now", timer: "Hunger timer", stool: "Did you pass stool this morning?", stoolHint: "We advise the ghee only after you have passed stool", unwell: "I feel unwell", checkin: "Evening check-in", send: "Send to Vaidya", msg: "Write to your Vaidya…",
    never: "Saathi never changes your dose, suggests medicines or diagnoses. In an emergency, call your Vaidya or 108." },
  hi: { today: "आज", plan: "योजना", vaidya: "वैद्य", learn: "जानें", dose: "आज की मात्रा", dinner: "क्या कल रात का खाना पच गया?", dinnerHint: "शरीर हल्का, साफ़ डकार", yes: "हाँ", no: "नहीं",
    take: "मैंने ले लिया", hungry: "अब भूख लगी है", timer: "भूख टाइमर", stool: "क्या आज सुबह मल त्याग हुआ?", stoolHint: "घी मल त्याग के बाद ही लें", unwell: "तबीयत ठीक नहीं", checkin: "शाम की जाँच", send: "वैद्य जी को भेजें", msg: "वैद्य जी को लिखें…",
    never: "साथी कभी आपकी मात्रा नहीं बदलता, दवा नहीं सुझाता, निदान नहीं करता। आपात स्थिति में वैद्य जी या 108 पर कॉल करें।" },
}

function Section({ children, className }: { children: ReactNode; className?: string }) {
  return <Card className={cn("gap-0 rounded-2xl py-0 shadow-none", className)}><CardContent className="p-5">{children}</CardContent></Card>
}

export default function Patient() {
  const [sp] = useSearchParams()
  const token = sp.get("t") || "ramesh-demo"
  const [D, setD] = useState<any>(null)
  const [tab, setTab] = useState("today")
  const [lang, setLang] = useState<string>(() => { try { return localStorage.getItem("saathi-lang") || "" } catch { return "" } })
  const [unwell, setUnwell] = useState(false)
  const [notice, setNotice] = useState<any>(null)
  const [recipe, setRecipe] = useState<any>(null)
  const load = useCallback(async () => { const d = await api(`/api/p/${token}`); setD(d); setLang(l => l || d.patient.lang || "en") }, [token])
  useEffect(() => { load().catch(e => toast.error(e.message)) }, [load])
  useEffect(() => { if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(() => {}) }, [])
  const t = (k: string) => (T[lang] || T.en)[k] || T.en[k]
  const setL = (l: string) => { setLang(l); try { localStorage.setItem("saathi-lang", l) } catch {} }
  const post = async (path: string, body: any, msg?: string) => { try { const r = await api(`/api/p/${token}/${path}`, body); if (msg) toast.success(msg); await load(); return r } catch (e: any) { toast.error(e.message) } }

  if (!D) return <div className="flex h-dvh items-center justify-center text-muted-foreground">Loading…</div>
  const c = D.course
  const phase = ({ snehapana: `Snehapana · day ${D.day} of max 7`, bridge: "Rest and preparation day", samsarjana: "Recovery diet", stopped: "Paused by your Vaidya" } as any)[c.phase]

  const tabs = [["today", Home], ["plan", ClipboardList], ["vaidya", MessageCircle], ["learn", BookOpen]] as const
  return (
    <div className="mx-auto flex min-h-dvh max-w-md flex-col bg-background">
      <header className="sticky top-0 z-20 flex items-center gap-3 border-b bg-background/90 px-4 py-3 backdrop-blur">
        <Logo letter="S" />
        <div className="min-w-0 flex-1"><div className="truncate font-bold tracking-tight">{D.patient.name}</div><div className="truncate text-xs text-muted-foreground">{phase}</div></div>
        <Button variant="outline" size="sm" className="rounded-full" onClick={() => setL(lang === "hi" ? "en" : "hi")}>{lang === "hi" ? "English" : "हिन्दी"}</Button>
      </header>

      <main className="flex flex-1 flex-col gap-3 px-4 pt-4 pb-28">
        {!c.joined ? <Onboarding D={D} lang={lang} setL={setL} t={t} post={post} />
          : tab === "today" ? <Today D={D} t={t} lang={lang} post={post} openUnwell={() => setUnwell(true)} openRecipe={setRecipe} token={token} reload={load} />
          : tab === "plan" ? <Plan D={D} lang={lang} openRecipe={setRecipe} />
          : tab === "vaidya" ? <Chat D={D} t={t} lang={lang} post={post} />
          : <Learn D={D} lang={lang} token={token} />}
      </main>

      {c.joined && (
        <nav className="fixed bottom-0 left-1/2 z-20 grid w-full max-w-md -translate-x-1/2 grid-cols-4 border-t bg-background/95 pb-[env(safe-area-inset-bottom)] backdrop-blur">
          {tabs.map(([k, Icon]) => (
            <button key={k} onClick={() => { setTab(k); scrollTo(0, 0) }} className={cn("flex flex-col items-center gap-1 py-2.5 text-[11px] font-semibold transition-colors", tab === k ? "text-foreground" : "text-muted-foreground")}>
              <span className={cn("flex h-7 w-12 items-center justify-center rounded-full transition-colors", tab === k && "bg-brand text-white")}><Icon className="size-4.5" /></span>{t(k)}
            </button>
          ))}
        </nav>
      )}

      <Dialog open={unwell} onOpenChange={setUnwell}>
        <DialogContent className="max-w-sm">
          <DialogHeader><DialogTitle className="text-xl font-bold">What are you feeling?</DialogTitle><DialogDescription>Your Vaidya is alerted straight away.</DialogDescription></DialogHeader>
          <div className="rounded-xl bg-destructive/8 p-3">
            <div className="mb-2 flex items-center gap-1.5 text-sm font-bold text-destructive"><Siren className="size-4" />Emergency · call 108 now</div>
            <div className="grid gap-2">{D.red_flags.filter((f: any) => f.action === "emergency").map((f: any) => <Button key={f.key} variant="destructive" className="h-11 justify-start" onClick={async () => { setUnwell(false); setNotice(await post("unwell", { flag: f.key })) }}>{f.label}</Button>)}</div>
          </div>
          <div className="rounded-xl bg-warn-soft p-3">
            <div className="mb-2 flex items-center gap-1.5 text-sm font-bold text-warn"><AlertTriangle className="size-4" />Tell your Vaidya today</div>
            <div className="grid grid-cols-2 gap-2">{D.red_flags.filter((f: any) => f.action !== "emergency").map((f: any) => <Button key={f.key} variant="outline" className="h-auto min-h-11 justify-start bg-background py-2 text-left whitespace-normal" onClick={async () => { setUnwell(false); setNotice(await post("unwell", { flag: f.key })) }}>{f.label}</Button>)}</div>
          </div>
        </DialogContent>
      </Dialog>

      <Dialog open={!!notice} onOpenChange={() => setNotice(null)}>
        <DialogContent className="max-w-sm">
          <DialogHeader><DialogTitle className={cn("text-xl font-bold", notice?.action === "emergency" ? "text-destructive" : "text-warn")}>{notice?.action === "emergency" ? "Call for help now" : "Your Vaidya has been alerted"}</DialogTitle></DialogHeader>
          <p className="text-[15px] leading-relaxed">{notice?.text}</p>
          <Speak text={notice?.text || ""} lang={lang} />
          {notice?.action === "emergency" && <Button size="lg" variant="destructive" className="h-12 bg-destructive text-white hover:bg-destructive/90" render={<a href="tel:108" />}><Phone />Call 108</Button>}
        </DialogContent>
      </Dialog>

      <Dialog open={!!recipe} onOpenChange={() => setRecipe(null)}>
        <DialogContent className="max-w-sm">
          {recipe && <>
            <DialogHeader><Eyebrow>Recipe</Eyebrow><DialogTitle className="text-2xl font-bold">{recipe.en} <span className="deva font-semibold text-muted-foreground">{recipe.hi}</span></DialogTitle><DialogDescription>{recipe.local}</DialogDescription></DialogHeader>
            <ol className="grid gap-3">{recipe.recipe.map((r: string, i: number) => <li key={i} className="flex gap-3 text-[15px]"><span className="flex size-6 flex-none items-center justify-center rounded-full bg-brand text-xs font-bold text-white">{i + 1}</span>{r}</li>)}</ol>
            <Speak text={recipe.recipe.join(" ")} lang={lang} />
            {recipe.vaidya_note && <div className="rounded-xl bg-warn-soft px-4 py-3 text-sm text-warn"><b>Your Vaidya's note for you:</b> {recipe.vaidya_note}</div>}
            <p className="text-xs text-muted-foreground">{D.plan?.note}</p>
          </>}
        </DialogContent>
      </Dialog>
    </div>
  )
}

function Onboarding({ D, lang, setL, t, post }: any) {
  const [share, setShare] = useState(true), [research, setResearch] = useState(false)
  const signed = D.consents?.snehapana?.signed
  return (
    <div className="flex flex-col gap-4 pt-6">
      <Eyebrow>Welcome to Saathi</Eyebrow>
      <h1 className="text-3xl leading-tight font-bold tracking-tight">{D.course.vaidya} has started your <span className="capitalize">{D.course.procedure}</span> course.</h1>
      <div className="grid grid-cols-2 gap-2">{[["hi", "हिन्दी"], ["en", "English"]].map(([k, l]) => <Button key={k} size="lg" variant={lang === k ? "default" : "outline"} className="h-12" onClick={() => setL(k)}>{l}</Button>)}</div>
      <AboutPanchakarma info={D.panchakarma[lang] || D.panchakarma.en} verse={D.panchakarma_verse} lang={lang} />
      {!signed ? <ConsentForm forms={D.consent_forms.snehapana} kind="snehapana" appLang={lang} onSign={b => post("consent", b, "Consent signed. Thank you.")} />
        : <Section className="bg-brand-soft"><p className="flex items-center gap-2 font-semibold text-brand"><CheckCircle2 className="size-5" />Consent signed {fmtTime(D.consents.snehapana.at)}</p></Section>}
      {signed && <>
      <Section className="bg-muted/50"><p className="text-sm leading-relaxed">{t("never")}</p></Section>
      <Label className="flex items-start gap-3 text-sm font-normal"><Checkbox checked={share} onCheckedChange={v => setShare(!!v)} className="mt-0.5" />Share my answers with my Vaidya and the clinic.</Label>
      <Label className="flex items-start gap-3 text-sm font-normal"><Checkbox checked={research} onCheckedChange={v => setResearch(!!v)} className="mt-0.5" />Optional: my course record, without my name, may help Ayurveda research.</Label>
      <Button size="lg" className="h-12 text-base" onClick={async () => { await post("join", { lang, share, research }); try { await Notification.requestPermission() } catch {} }}>Start</Button>
      </>}
    </div>
  )
}

function Today({ D, t, lang, post, openUnwell, openRecipe, token, reload }: any) {
  const c = D.course, d = D.today_dose
  return (
    <>
      {D.alerts.map((a: any, i: number) => (
        <Section key={i} className="border-destructive/30 bg-destructive/6"><div className="flex gap-3"><AlertTriangle className="size-5 flex-none text-destructive" /><div><p className="font-semibold text-destructive">{a.text}</p><Speak text={a.text} lang={lang} /></div></div></Section>
      ))}

      {c.phase === "snehapana" && <>
        {c.dose_hold && <Section className="border-saffron/50 bg-warn-soft"><p className="font-semibold text-warn">Your next dose is on hold. Your Vaidya will call you. Don't take ghee until they reply.</p></Section>}
        {!d ? <Section><Eyebrow>{t("dose")}</Eyebrow><p className="mt-2 text-muted-foreground">Your Vaidya hasn't set today's dose yet. You'll get a reminder as soon as they do.</p></Section> : (
          <Card className="gap-0 overflow-hidden rounded-2xl py-0 shadow-none">
            <div className="bg-brand px-5 pt-5 pb-6 text-white">
              <div className="text-[11px] font-bold tracking-[0.08em] uppercase opacity-75">{t("dose")} · set by {d.set_by}</div>
              <div className="mt-1 flex items-baseline gap-2"><span className="num text-6xl font-bold tracking-tighter">{d.ml}</span><span className="text-xl font-semibold">ml</span><span className="ml-1 opacity-80">{c.ghee}</span></div>
              <p className="mt-1 text-sm opacity-85">Warm slightly · early morning · empty stomach · then sip warm water</p>
              <Speak className="text-white hover:bg-white/15 hover:text-white" lang={lang} text={`Today's dose is ${d.ml} millilitres of ${c.ghee}. Take it warm, early morning, on an empty stomach, then sip warm water.`} />
            </div>
            <CardContent className="flex flex-col gap-4 p-5">
              {d.note && <div className="rounded-xl bg-warn-soft px-4 py-3 text-sm text-warn"><b>Vaidya's note:</b> {d.note}</div>}
              {d.status === "taken" ? <div className="flex items-center gap-2 font-semibold text-brand"><CheckCircle2 className="size-5" />Taken at {fmtTime(d.taken_at)}</div> : <>
                <div>
                  <div className="font-semibold">1. {t("stool")}</div><div className="text-sm text-muted-foreground">{t("stoolHint")}</div>
                  <div className="mt-2 grid grid-cols-2 gap-2">
                    <Button size="lg" className="h-11" variant={d.stool_morning === true ? "default" : "outline"} onClick={() => post("dose", { event: "stool_morning", value: true })}>{t("yes")}</Button>
                    <Button size="lg" className="h-11" variant={d.stool_morning === false ? "default" : "outline"} onClick={() => post("dose", { event: "stool_morning", value: false })}>{t("no")}</Button>
                  </div>
                  {d.stool_morning === false && <p className="mt-2 rounded-xl bg-warn-soft px-4 py-3 text-sm text-warn">Wait for now. Sip warm water and tap Yes once you have passed stool. Your Vaidya has been told.</p>}
                </div>
                <div>
                  <div className="font-semibold">2. {t("dinner")}</div><div className="text-sm text-muted-foreground">{t("dinnerHint")}</div>
                  <div className="mt-2 grid grid-cols-2 gap-2">
                    <Button size="lg" className="h-11" variant={d.dinner_digested === true ? "default" : "outline"} onClick={() => post("dose", { event: "dinner_digested", value: true })}>{t("yes")}</Button>
                    <Button size="lg" className="h-11" variant={d.dinner_digested === false ? "default" : "outline"} onClick={() => post("dose", { event: "dinner_digested", value: false })}>{t("no")}</Button>
                  </div>
                  {d.dinner_digested === false && <p className="mt-2 rounded-xl bg-warn-soft px-4 py-3 text-sm text-warn">Wait. Don't take the ghee yet. Your Vaidya has been told; take it only when they say.</p>}
                </div>
                <div>
                  <div className="font-semibold">3. {t("take")}</div>
                  <Button size="lg" className="mt-2 h-14 w-full text-base" disabled={d.stool_morning !== true || d.dinner_digested !== true || c.dose_hold} onClick={() => post("dose", { event: "taken" }, "Noted. Sip warm water when thirsty.")}><Check />{d.ml} ml</Button>
                </div>
              </>}
              <VerseRef v={D.verses["Ca.1.13.61"]} className="mt-0" />
            </CardContent>
          </Card>
        )}
        {d?.status === "taken" && !d.hunger_at && <DigestTimer from={d.taken_at} t={t} onHungry={() => post("dose", { event: "hungry" })} v={D.verses["Ca.1.13.22"]} />}
        {d?.hunger_at && <Hungry d={d} t={t} post={post} />}
        <Checkin D={D} t={t} post={post} />
        {D.restriction && <Section><Eyebrow>How long to keep the restrictions</Eyebrow><p className="mt-2">{D.restriction.text}</p><Speak text={D.restriction.text} lang={lang} /><VerseRef v={D.restriction.verse} /></Section>}
      </>}

      {c.phase === "bridge" && <>
        <Section className="bg-brand-soft"><p className="text-lg font-bold text-brand">Your Vaidya says you are ready.</p><p className="mt-1 text-sm">Tomorrow is your Vamana day at the clinic. Today: rest, oil massage and steam as your Vaidya told you, and the dinner they advise.</p></Section>
        {D.consents?.vamana?.signed ? <Section><p className="flex items-center gap-2 font-semibold text-brand"><CheckCircle2 className="size-5" />Consent signed {fmtTime(D.consents.vamana.at)}</p></Section>
          : <ConsentForm forms={D.consent_forms.vamana} kind="vamana" appLang={lang} onSign={b => post("consent", b, "Consent signed. Your Vaidya can see it.")} />}
      </>}

      {c.phase === "samsarjana" && D.care && <>
        <Section>
          <Eyebrow>Care period</Eyebrow>
          <div className="mt-1 flex items-baseline gap-2"><span className="num text-5xl font-bold tracking-tighter">{D.care.day}</span><span className="text-lg font-semibold text-muted-foreground">/ {D.care.days} days</span></div>
          <Progress value={Math.min(100, (100 * D.care.day) / D.care.days)} className="mt-3" />
          <p className="mt-3 text-sm text-muted-foreground">Take care for twice as long as the therapy took. Keep the do and avoid list until day {D.care.days}.</p>
          <VerseRef v={D.care.verse} />
        </Section>
        {(() => { const next = D.plan.slots.find((s: any) => s.status !== "done"); return next && (
          <Card className="gap-0 overflow-hidden rounded-2xl py-0 shadow-none">
            <div className="bg-brand px-5 py-5 text-white"><div className="text-[11px] font-bold tracking-[0.08em] uppercase opacity-75">Next · meal {next.n} · {next.time}, {new Date(next.date).toLocaleDateString([], { day: "numeric", month: "short" })}</div>
              <div className="mt-1 text-3xl font-bold tracking-tight">{next.en} <span className="deva text-2xl font-semibold opacity-80">{next.hi}</span></div><p className="mt-1 text-sm opacity-85">{next.local}</p>
              {next.vaidya_note && <p className="mt-3 rounded-xl bg-white/15 px-3 py-2 text-sm"><b>Your Vaidya's note:</b> {next.vaidya_note}</p>}</div>
            <CardContent className="grid grid-cols-2 gap-2 p-4">
              <Button size="lg" variant="outline" className="h-12" onClick={() => openRecipe(next)}><ChefHat />Recipe</Button>
              <MealPhoto n={next.n} token={token} reload={reload} />
            </CardContent>
          </Card>) })()}
      </>}

      {c.phase === "stopped" && <Section className="bg-warn-soft"><p className="font-semibold text-warn">Your Vaidya has paused this course. Please follow their advice and message them with any questions.</p></Section>}

      <Button size="lg" variant="outline" className="mt-2 h-14 border-destructive/40 text-base font-bold text-destructive hover:bg-destructive/8 hover:text-destructive" onClick={openUnwell}><Siren />{t("unwell")}</Button>
      <p className="px-2 text-center text-xs text-muted-foreground">{t("never")}</p>
    </>
  )
}

function DigestTimer({ from, t, onHungry, v }: any) {
  const [now, setNow] = useState(Date.now())
  useEffect(() => { const i = setInterval(() => setNow(Date.now()), 15000); return () => clearInterval(i) }, [])
  const m = Math.max(0, Math.floor((now - new Date(from).getTime()) / 60000))
  return (
    <Section className="border-saffron/50 bg-warn-soft">
      <div className="flex items-center gap-3"><Timer className="size-6 text-warn" /><div className="flex-1"><div className="font-bold text-warn">{t("timer")}</div><div className="text-xs text-warn/80">Only warm water until you feel real hunger</div></div>
        <div className="num text-4xl font-bold tracking-tighter text-warn">{Math.floor(m / 60)}:{String(m % 60).padStart(2, "0")}</div></div>
      <Button size="lg" className="mt-4 h-14 w-full text-base" onClick={onHungry}>{t("hungry")}</Button>
      <p className="mt-3 text-xs text-warn/90">Tap only when you feel real hunger, not just because it is mealtime. Your Vaidya reads this time when setting tomorrow's dose.</p>
      <VerseRef v={v} />
    </Section>
  )
}

function Checkin({ D, t, post }: any) {
  const [a, setA] = useState<Record<string, any>>({ hunger_ok: true })
  if (D.checkins.find((x: any) => x.day === D.day)) return <Section className="bg-brand-soft"><p className="flex items-center gap-2 font-semibold text-brand"><CheckCircle2 className="size-5" />{t("checkin")} sent today. Thank you.</p></Section>
  const Q = ({ k, label, opts }: { k: string; label: string; opts: [string, string][] }) => (
    <div><div className="mb-2 text-sm font-semibold">{label}</div>
      <div className="grid grid-cols-2 gap-2">{opts.map(([v, l]) => <Button key={v} variant={a[k] === v ? "default" : "outline"} className="h-auto min-h-11 py-2 whitespace-normal" onClick={() => setA({ ...a, [k]: v })}>{l}</Button>)}</div></div>
  )
  const keys = ["stool", "oily", "flatus", "ghee_feeling", "sleep"], n = keys.filter(k => a[k]).length
  return (
    <Section>
      <div className="flex items-center justify-between"><Eyebrow>{t("checkin")}</Eyebrow><span className="num text-xs font-semibold text-muted-foreground">{n} / {keys.length}</span></div>
      <Progress value={(100 * n) / keys.length} className="mt-2 mb-4" />
      <div className="flex flex-col gap-4">
        <Q k="stool" label="Stool today" opts={[["hard", "Hard"], ["normal", "Normal"], ["soft", "Soft, unformed"], ["semi_solid", "Semi-solid"]]} />
        <Q k="oily" label="Was it oily?" opts={[["yes", t("yes")], ["no", t("no")]]} />
        <Q k="flatus" label="Gas" opts={[["easy", "Passes easily"], ["bloated", "Bloated"]]} />
        <Q k="ghee_feeling" label="How do you feel about the ghee now?" opts={[["ok", "Fine"], ["mild", "Don't like it"], ["nausea", "Nausea at the sight"], ["vomit", "I vomited"]]} />
        <Q k="sleep" label="How did you sleep last night?" opts={[["sound", "Sound sleep"], ["interrupted", "Interrupted"], ["difficult", "Hard to fall asleep"]]} />
        <Label className="flex items-center gap-3 font-normal"><Checkbox checked={a.hunger_ok} onCheckedChange={v => setA({ ...a, hunger_ok: !!v })} />I felt real hunger after the dose today</Label>
        <Button size="lg" className="h-12 text-base" disabled={n < keys.length} onClick={() => post("checkin", a, "Sent to your Vaidya")}>{t("send")}</Button>
      </div>
    </Section>
  )
}

function Hungry({ d, t, post }: any) {
  const [what, setWhat] = useState("")
  const h = d.hunger_min ?? d.digest_min, b = d.ate_between
  return (
    <Section className="bg-brand-soft">
      <p className="font-semibold text-brand">Hungry {Math.floor(h / 60)} h {h % 60} min after the ghee.</p>
      <p className="text-sm text-muted-foreground">Your Vaidya can see this. Eat thin warm rice gruel now.</p>
      {!b ? <div className="mt-4 rounded-xl bg-background p-3">
        <div className="text-sm font-semibold">Did you eat or drink anything before you felt hungry? Tea, a snack, anything.</div>
        <Input className="mt-2 h-10" placeholder="If yes, what? (e.g. half a cup of tea)" value={what} onChange={e => setWhat(e.target.value)} />
        <div className="mt-2 grid grid-cols-2 gap-2">
          <Button variant="outline" className="h-11" onClick={() => post("dose", { event: "between", value: true, what })}>{t("yes")}</Button>
          <Button variant="outline" className="h-11" onClick={() => post("dose", { event: "between", value: false })}>{t("no")}, only water</Button>
        </div></div>
        : <p className="mt-2 text-sm">{b.value ? `Noted: you had ${b.what || "something"} before hunger.` : "Noted: only warm water before hunger."}</p>}
    </Section>
  )
}

function MealPhoto({ n, token, reload }: any) {
  const ref = useRef<HTMLInputElement>(null)
  const onFile = (f?: File) => {
    if (!f) return
    const img = new Image()
    img.onload = async () => {
      const cv = document.createElement("canvas"), s = Math.min(1, 1024 / Math.max(img.width, img.height))
      cv.width = img.width * s; cv.height = img.height * s; cv.getContext("2d")!.drawImage(img, 0, 0, cv.width, cv.height)
      await api(`/api/p/${token}/meal`, { n, status: "done", photo: cv.toDataURL("image/jpeg", 0.7) }); toast.success("Meal noted. Photo sent to your Vaidya."); reload()
    }
    img.src = URL.createObjectURL(f)
  }
  return <>
    <input ref={ref} type="file" accept="image/*" capture="environment" className="hidden" onChange={e => onFile(e.target.files?.[0])} />
    <Button size="lg" className="h-12" onClick={() => ref.current?.click()}><Camera />I ate it</Button>
  </>
}

function Plan({ D, lang, openRecipe }: any) {
  const A = D.advice
  return (
    <>
      {D.plan ? <>
        <div className="px-1"><Eyebrow>Recovery diet</Eyebrow><h2 className="mt-1 text-2xl font-bold tracking-tight">{D.plan.label} · {D.plan.meals} meals</h2><p className="text-sm text-muted-foreground">Tap a meal for its recipe.</p><VerseRef v={D.verses["Ca.8.1.11"]} /></div>
        <Section className="p-0"><div className="divide-y">
          {D.plan.slots.map((s: any) => (
            <div role="button" tabIndex={0} key={s.n} onClick={() => openRecipe(s)} className="flex w-full cursor-pointer items-center gap-3 px-1 py-3 text-left transition-colors hover:bg-muted/50">
              <span className={cn("num flex size-8 flex-none items-center justify-center rounded-full text-sm font-bold", s.status === "done" ? "bg-brand text-white" : "bg-muted text-muted-foreground")}>{s.status === "done" ? <Check className="size-4" /> : s.n}</span>
              <div className="min-w-0 flex-1"><div className="font-semibold">{s.en} <span className="deva font-normal text-muted-foreground">{s.hi}</span></div><div className="truncate text-sm text-muted-foreground">{s.local}</div>{s.vaidya_note && <div className="mt-0.5 truncate text-xs font-semibold text-warn">Vaidya's note: {s.vaidya_note}</div>}</div>
              {s.photo && <PhotoZoom src={s.photo} className="size-10" />}
              <div className="text-right text-xs text-muted-foreground"><div className="font-semibold capitalize">Meal {s.n} · {s.time}</div>{new Date(s.date).toLocaleDateString([], { day: "numeric", month: "short" })}</div>
            </div>))}
        </div></Section>
      </> : D.doses.length > 0 && (
        <Section>
          <Eyebrow>Your doses so far</Eyebrow>
          <div className="mt-4 flex h-36 items-end gap-2">{D.doses.map((d: any) => <div key={d.day} className="flex flex-1 flex-col items-center gap-1"><span className="num text-xs font-bold">{d.ml}</span><div className={cn("w-full rounded-t-lg", d.status === "taken" ? "bg-brand" : "bg-brand/25")} style={{ height: `${20 + d.ml / 1.6}px` }} /><span className="text-[11px] text-muted-foreground">D{d.day}</span></div>)}</div>
          <p className="mt-3 text-sm text-muted-foreground">Your Vaidya raises the dose step by step for up to 7 days, until the readiness signs appear.</p>
          <VerseRef v={D.verses["Ca.1.13.58"]} />
        </Section>
      )}
      <Section>
        <Eyebrow>Please do</Eyebrow>
        <ul className="mt-3 flex flex-col gap-3">{A.do.map((a: any, i: number) => <li key={i} className="flex gap-3"><span className="mt-0.5 flex size-5 flex-none items-center justify-center rounded-full bg-brand-soft text-brand"><Check className="size-3.5" /></span><div className="flex-1">{a.text}<VerseRef v={a.verse} className="mt-1" /></div></li>)}</ul>
      </Section>
      <Section>
        <div className="flex items-center justify-between"><Eyebrow>Avoid, and do this instead</Eyebrow><Speak lang={lang} text={"Please avoid: " + A.avoid.map((a: any) => `${a.text}. Instead: ${a.instead}`).join(". ")} /></div>
        <ul className="mt-3 flex flex-col gap-4">{A.avoid.map((a: any, i: number) => (
          <li key={i} className="flex gap-3"><span className="mt-0.5 flex size-5 flex-none items-center justify-center rounded-full bg-destructive/10 text-destructive"><X className="size-3.5" /></span>
            <div className="flex-1"><div className="font-semibold">{a.text}</div><div className="text-sm text-muted-foreground">Instead: {a.instead}</div><VerseRef v={a.verse} className="mt-1" /></div></li>))}</ul>
      </Section>
    </>
  )
}

function Chat({ D, t, lang, post }: any) {
  return (
    <div className="flex flex-1 flex-col gap-4">
      <Section className="py-0"><div className="flex items-center gap-3">
        <div className="flex size-10 items-center justify-center rounded-full bg-brand-soft font-bold text-brand">{D.course.vaidya.split(" ").slice(-1)[0][0]}</div>
        <div className="flex-1"><div className="font-bold">{D.course.vaidya}</div><div className="text-xs text-muted-foreground">{D.course.clinic} · replies 7 am to 9 pm</div></div>
        <Button variant="outline" size="icon-lg" className="rounded-full" aria-label="Call" render={<a href="tel:108" />}><Phone /></Button>
      </div></Section>
      <div className="flex flex-1 flex-col gap-4">
        {D.messages.map((m: any) => (
          <Message key={m.id} align={m.from === "patient" ? "end" : "start"}>
            <MessageContent>
              <Bubble variant={m.from === "patient" ? "default" : "outline"}><BubbleContent className="text-[15px]">{m.text}</BubbleContent></Bubble>
              <MessageFooter>{fmtTime(m.at)}{m.from !== "patient" && <Speak text={m.text} lang={lang} className="ml-2" />}</MessageFooter>
            </MessageContent>
          </Message>))}
      </div>
      <div className="sticky bottom-24"><Composer placeholder={t("msg")} onSend={txt => post("message", { text: txt })} /></div>
    </div>
  )
}

function Learn({ D, lang, token }: any) {
  return (
    <>
      <AboutPanchakarma info={D.panchakarma[lang] || D.panchakarma.en} verse={D.panchakarma_verse} lang={lang} compact />
      <Section>
        <Eyebrow>Signs your body is ready</Eyebrow><p className="text-sm text-muted-foreground">Your Vaidya decides. These come from your check-ins.</p>
        <div className="mt-3 grid gap-2">{D.signs.map((s: any) => <div key={s.key} className="flex items-center gap-3"><span className={cn("flex size-6 items-center justify-center rounded-full", s.present ? "bg-brand text-white" : "border-2 border-muted")}>{s.present && <Check className="size-3.5" />}</span><span className="flex-1 text-sm">{s.label}</span><span className="deva text-xs text-muted-foreground">{s.sanskrit}</span></div>)}</div>
        <VerseRef v={D.verses["Ca.1.13.58"]} />
      </Section>
      <div className="flex h-[70dvh] flex-col"><GranthChat compact lang={lang} ask={q => api(`/api/p/${token}/ask`, { q })} /></div>
    </>
  )
}

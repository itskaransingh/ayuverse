import { NavLink } from "react-router-dom"
import { Logo } from "./bits"
import { cn } from "@/lib/utils"

const LINKS = [["/console", "Console"], ["/granth", "Granth"], ["/pramana", "Pramana"]]

export function TopBar({ letter, title, sub }: { letter: string; title: string; sub: string }) {
  return (
    <header className="sticky top-0 z-20 border-b bg-background/85 backdrop-blur">
      <div className="mx-auto flex h-16 max-w-7xl items-center gap-3 px-4 sm:px-6">
        <NavLink to="/"><Logo letter={letter} /></NavLink>
        <div className="min-w-0 flex-1">
          <div className="truncate text-base font-bold tracking-tight">{title}</div>
          <div className="truncate text-xs text-muted-foreground">{sub}</div>
        </div>
        <nav className="flex gap-1">
          {LINKS.map(([to, label]) => (
            <NavLink key={to} to={to} className={({ isActive }) => cn("rounded-lg px-3 py-1.5 text-sm font-semibold transition-colors", isActive ? "bg-foreground text-background" : "text-muted-foreground hover:bg-muted hover:text-foreground")}>{label}</NavLink>
          ))}
        </nav>
      </div>
    </header>
  )
}

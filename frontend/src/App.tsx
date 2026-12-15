import { BrowserRouter, Route, Routes } from "react-router-dom"
import { Toaster } from "@/components/ui/sonner"
import { TooltipProvider } from "@/components/ui/tooltip"
import Home from "@/pages/Home"
import Patient from "@/pages/Patient"
import Console from "@/pages/Console"
import Granth from "@/pages/Granth"
import Pramana from "@/pages/Pramana"
import CasePaper from "@/pages/CasePaper"

export default function App() {
  return (
    <TooltipProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/patient" element={<Patient />} />
          <Route path="/console" element={<Console />} />
          <Route path="/granth" element={<Granth />} />
          <Route path="/pramana" element={<Pramana />} />
          <Route path="/case" element={<CasePaper />} />
        </Routes>
      </BrowserRouter>
      <Toaster position="top-center" richColors />
    </TooltipProvider>
  )
}

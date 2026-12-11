
import { NavLink, Link } from "react-router-dom";
import {
  Activity,
  Crosshair,
  Database,
  FileCheck2,
  FlaskConical,
  Network,
  Radar,
  ShieldAlert,
  Telescope,
  Orbit,
  CircleDot
} from "lucide-react";
import type { ReactNode } from "react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { useResearchMode } from "@/lib/researchContext";

const navItems = [
  ["/", "Overview", Activity],
  ["/analysis", "Image Lab", Crosshair],
  ["/anomalies", "Anomalies", Radar],
  ["/federated", "Federation", Network],
  ["/evaluation", "Evaluation", FileCheck2],
  ["/datasets", "Survey Library", Database]
] as const;

interface LayoutProps {
  children: ReactNode;
  eyebrow: string;
  title: string;
  description: string;
}

export default function ResearchLayout({
  children,
  eyebrow,
  title,
  description
}: LayoutProps) {
  const { demoMode, setDemoMode } = useResearchMode();

  return (
    <div className="relative min-h-screen overflow-hidden bg-[#080909] text-[#f2f0e9]">
      <div className="pointer-events-none fixed inset-0 z-0 astro-grid" />
      <div className="space-stars" />

      <header className="sticky top-0 z-50 border-b border-white/[0.08] bg-[#090a09]/90 backdrop-blur-2xl">
        <div className="mx-auto flex h-[66px] max-w-[1680px] items-center justify-between gap-5 px-4 sm:px-7">
          <Link to="/" className="group flex shrink-0 items-center gap-3">
            <div className="relative grid h-10 w-10 place-items-center rounded-full border border-[#c7ad7b]/40 bg-[#c7ad7b]/[0.07] text-[#d9c49c] transition group-hover:border-[#d9c49c]/80">
              <Telescope size={19} strokeWidth={1.35} />
              <span className="absolute -right-0.5 -top-0.5 h-2 w-2 rounded-full bg-[#c7ad7b] animate-pulse-glow" />
            </div>
            <div>
              <p className="text-[17px] font-medium tracking-[0.13em] text-[#e9e1d1]">
                GALAXY
              </p>
              <p className="-mt-0.5 font-mono text-[8px] tracking-[0.28em] text-[#a89a7d]">
                RESEARCH OBSERVATORY
              </p>
            </div>
          </Link>

          <nav className="hidden items-center gap-1 xl:flex">
            {navItems.map(([path, label, Icon]) => (
              <NavLink
                key={path}
                to={path}
                end={path === "/"}
                className={({ isActive }) =>
                  `flex items-center gap-2 rounded-full px-3 py-2 text-[11px] transition-all ${
                    isActive
                      ? "bg-[#c7ad7b]/10 text-[#e4cfaa]"
                      : "text-[#92918b] hover:bg-white/[0.05] hover:text-white"
                  }`
                }
              >
                <Icon size={13} strokeWidth={1.5} />
                {label}
              </NavLink>
            ))}
          </nav>

          <div className="flex shrink-0 items-center gap-3">
            <div className="hidden items-center gap-2 rounded-full border border-white/[0.09] px-3 py-2 text-[10px] text-[#92918b] md:flex">
              <CircleDot size={11} className="text-[#c7ad7b]" />
              OBSERVATORY NETWORK
            </div>
            <div className="hidden h-7 w-px bg-white/10 sm:block" />
            <Button
              variant="outline"
              size="sm"
              className="border-[#c7ad7b]/25 bg-[#c7ad7b]/[0.06] text-[#d8c49e] hover:bg-[#c7ad7b]/15"
              onClick={() => setDemoMode(!demoMode)}
              aria-pressed={demoMode}
            >
              <ShieldAlert size={13} />
              {demoMode ? "Demo" : "Live"}
            </Button>
          </div>
        </div>

        <nav className="flex gap-1 overflow-x-auto border-t border-white/[0.045] px-3 py-2 xl:hidden">
          {navItems.map(([path, label, Icon]) => (
            <NavLink
              key={path}
              to={path}
              end={path === "/"}
              className={({ isActive }) =>
                `flex shrink-0 items-center gap-2 rounded-full px-3 py-2 text-[10px] ${
                  isActive
                    ? "bg-[#c7ad7b]/10 text-[#e4cfaa]"
                    : "text-[#92918b] hover:bg-white/[0.05]"
                }`
              }
            >
              <Icon size={13} />
              {label}
            </NavLink>
          ))}
        </nav>
      </header>

      {demoMode && (
        <div className="relative z-10 border-b border-[#c7ad7b]/15 bg-[#c7ad7b]/[0.045] px-4 py-2 text-center font-mono text-[9px] uppercase tracking-[0.16em] text-[#c7ad7b]">
          Simulation environment · Research metrics are shown only when verified by the backend
        </div>
      )}

      <main className="relative z-10 mx-auto max-w-[1680px] px-3 py-5 sm:px-6 lg:px-8 lg:py-7">
        {title && (
          <div className="mb-6 animate-fade-up">
            <div className="mb-2 flex items-center gap-2">
              <Orbit size={13} className="text-[#c7ad7b]" />
              <p className="eyebrow">{eyebrow}</p>
            </div>
            <h1 className="text-2xl font-light tracking-tight text-[#f1eee7] sm:text-3xl">
              {title}
            </h1>
            <p className="mt-2 max-w-3xl text-sm leading-6 text-[#96958e]">
              {description}
            </p>
          </div>
        )}
        {children}
      </main>

      <footer className="relative z-10 mx-auto flex max-w-[1680px] items-center justify-between gap-3 border-t border-white/[0.07] px-5 py-5 text-[9px] tracking-[0.12em] text-[#77766f] sm:px-8">
        <span>GALAXY RESEARCH OBSERVATORY · FED-CV</span>
        <span className="flex items-center gap-2">
          <span className="h-1.5 w-1.5 rounded-full bg-[#c7ad7b]" />
          SCIENTIFIC WORKSPACE
        </span>
      </footer>
    </div>
  );
}

export function Panel({
  children,
  className = ""
}: {
  children: ReactNode;
  className?: string;
}) {
  return (
    <section className={`space-glass rounded-xl ${className}`}>
      {children}
    </section>
  );
}

export function SectionHeading({
  label,
  detail
}: {
  label: string;
  detail?: string;
}) {
  return (
    <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
      <h2 className="eyebrow">{label}</h2>
      {detail && <span className="text-[10px] text-[#85847d]">{detail}</span>}
    </div>
  );
}

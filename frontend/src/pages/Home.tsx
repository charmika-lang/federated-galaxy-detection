
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  Activity,
  ArrowUpRight,
  AudioWaveform,
  Database,
  Play,
  ShieldAlert,
  Telescope,
  Orbit,
  Satellite,
  CircleDot,
  Radio,
  Sparkles,
  Users,
  ScanSearch
} from "lucide-react";
import type { ReactNode } from "react";
import { toast } from "sonner";
import ResearchLayout, { Panel } from "@/components/ResearchLayout";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { apiGet, apiPost } from "@/lib/api";
import {
  DATASET_CATALOGUE,
  type HealthResponse,
  type DatasetStatusResponse,
  type TrainingStatus,
  type ModelStatus
} from "@/lib/research";
import { useResearchMode } from "@/lib/researchContext";

export default function Home() {
  const { demoMode } = useResearchMode();
  const client = useQueryClient();

  const health = useQuery({
    queryKey: ["health"],
    queryFn: () => apiGet<HealthResponse>("/health"),
    retry: false
  });

  const datasets = useQuery({
    queryKey: ["datasets"],
    queryFn: () => apiGet<DatasetStatusResponse>("/datasets/status"),
    retry: false
  });

  const training = useQuery({
    queryKey: ["training"],
    queryFn: () => apiGet<TrainingStatus>("/training/status"),
    retry: false,
    refetchInterval: 3000
  });

  const model = useQuery({
    queryKey: ["model"],
    queryFn: () => apiGet<ModelStatus>("/models/status"),
    retry: false
  });

  const startTraining = useMutation({
    mutationFn: () => apiPost<TrainingStatus>("/training/start", {
      dataset_id: "mwalmsley/gz2",
      max_samples: 200,
      epochs: 1,
      seed: 42
    }),
    onSuccess: () => {
      client.invalidateQueries({ queryKey: ["training"] });
      toast.success("Baseline training requested");
    },
    onError: () => toast.error("Training could not be started")
  });

  const records = datasets.data?.datasets ?? DATASET_CATALOGUE;
  const imageCount = records.reduce(
    (sum, item) => sum + (item.usable_samples ?? 0),
    0
  );

  const backendOnline = health.isSuccess;
  const trainingStatus = training.data?.status ?? "Unknown";

  return (
    <ResearchLayout eyebrow="" title="" description="">
      <div className="space-y-4 animate-fade-up">

        {/* TOP MISSION STRIP */}
        <div className="flex flex-wrap items-center justify-between gap-3 px-1">
          <div>
            <p className="eyebrow flex items-center gap-2">
              <span className="h-1.5 w-1.5 rounded-full bg-[#c7ad7b] animate-pulse-glow" />
              DEEP SPACE RESEARCH NETWORK
            </p>
            <h1 className="mt-2 text-2xl font-light tracking-tight text-[#f0ede5] sm:text-3xl">
              The universe, <span className="gold-text italic">decoded.</span>
            </h1>
          </div>
          <div className="flex items-center gap-2 text-[10px] text-[#96958e]">
            <span className={`h-1.5 w-1.5 rounded-full ${backendOnline ? "bg-emerald-400" : "bg-amber-400"}`} />
            {backendOnline ? "BACKEND CONNECTED" : "AWAITING BACKEND"}
          </div>
        </div>

        {/* MAIN OBSERVATORY GRID */}
        <div className="grid min-h-[610px] gap-3 xl:grid-cols-[225px_minmax(0,1fr)_265px]">

          {/* LEFT MISSION RAIL */}
          <Panel className="flex flex-col justify-between overflow-hidden p-5">
            <div>
              <p className="eyebrow">CURRENT MISSION</p>
              <div className="mt-5">
                <p className="text-[10px] uppercase tracking-[0.17em] text-[#8e8c83]">
                  Galaxy morphology
                </p>
                <h2 className="mt-2 text-[27px] font-light leading-tight tracking-tight">
                  Deep
                  <br />
                  <span className="gold-text">Field</span>
                  <br />
                  Survey
                </h2>
                <Badge className="mt-3 border border-[#c7ad7b]/25 bg-[#c7ad7b]/10 text-[9px] tracking-wider text-[#d8c49e]">
                  FEDERATED CV
                </Badge>
                <p className="mt-4 text-xs leading-6 text-[#99978f]">
                  Exploring galaxy morphology across astronomical surveys using transparent machine learning.
                </p>
              </div>

              <div className="mt-6 rounded-lg border border-white/[0.09] bg-black/20 p-3">
                <p className="eyebrow">MISSION OBJECTIVE</p>
                <div className="mt-3 flex items-center gap-2 text-xs text-[#d8d2c5]">
                  <ScanSearch size={14} className="gold-text" />
                  Morphology classification
                </div>
                <div className="mt-3 flex items-center gap-2 text-xs text-[#d8d2c5]">
                  <Orbit size={14} className="gold-text" />
                  Cross-survey learning
                </div>
                <div className="mt-3 flex items-center gap-2 text-xs text-[#d8d2c5]">
                  <Sparkles size={14} className="gold-text" />
                  Anomaly investigation
                </div>
              </div>
            </div>

            <div className="mt-8">
              <div className="flex items-center justify-between">
                <p className="text-xs text-[#c9c3b7]">System status</p>
                <span className="flex items-center gap-1.5 text-[9px] text-[#a6a196]">
                  <span className={`h-1.5 w-1.5 rounded-full ${backendOnline ? "bg-emerald-400" : "bg-amber-400"}`} />
                  {backendOnline ? "ONLINE" : "STANDBY"}
                </span>
              </div>

              <div className="my-3 h-px bg-white/10" />

              <div className="grid grid-cols-2 gap-3">
                <MiniStat label="SURVEYS" value={String(datasets.data?.total ?? records.length)} />
                <MiniStat label="CLIENTS" value="4" />
                <MiniStat label="MODEL" value={model.data?.available ? "READY" : "PENDING"} />
                <MiniStat label="DEVICE" value={health.data?.device ?? "—"} />
              </div>

              <div className="mt-4 flex items-center gap-2 text-[9px] text-[#77766f]">
                <Radio size={12} />
                LOCAL RESEARCH ENVIRONMENT
              </div>
            </div>
          </Panel>

          {/* CENTRAL CINEMATIC GALAXY WINDOW */}
          <div className="flex min-h-[420px] flex-col gap-3">
            <section className="hero-image group relative flex min-h-[420px] flex-1 flex-col justify-between overflow-hidden rounded-xl border border-[#c7ad7b]/20">
              <div className="absolute inset-0 z-[1] bg-gradient-to-b from-black/20 via-transparent to-black/70" />

              {/* Decorative orbital rings */}
              <div className="pointer-events-none absolute left-[55%] top-[48%] z-[2] h-[290px] w-[290px] -translate-x-1/2 -translate-y-1/2 rounded-full border border-white/10 sm:h-[410px] sm:w-[410px]">
                <div className="absolute inset-[-22px] rounded-full border border-[#d5bd91]/20" />
                <div className="absolute inset-[-52px] rounded-full border border-white/[0.07]" />
                <div className="absolute -right-1 top-1/2 h-2 w-2 rounded-full bg-[#e4d0a6] shadow-[0_0_16px_4px_rgba(228,208,166,0.45)]" />
              </div>

              <div className="relative z-10 flex items-start justify-between p-5 sm:p-7">
                <div>
                  <p className="eyebrow">OBSERVATION 001 · DEEP FIELD</p>
                  <h2 className="mt-3 max-w-xl text-3xl font-light leading-tight tracking-tight text-white sm:text-5xl">
                    Beyond the
                    <br />
                    <span className="italic text-[#e2d0ad]">visible universe.</span>
                  </h2>
                  <p className="mt-4 max-w-sm text-xs leading-6 text-white/65">
                    Mapping the structure, morphology and hidden patterns of distant galaxies.
                  </p>
                </div>
                <div className="hidden rounded-full border border-white/20 bg-black/20 p-3 text-white/70 backdrop-blur-md sm:block">
                  <Telescope size={20} strokeWidth={1.2} />
                </div>
              </div>

              <div className="relative z-10 flex flex-wrap items-end justify-between gap-4 p-5 sm:p-7">
                <div>
                  <p className="font-mono text-[9px] tracking-[0.2em] text-white/55">
                    GALAXY RESEARCH LAB
                  </p>
                  <p className="mt-1 text-sm text-white/90">
                    A new perspective on cosmic morphology.
                  </p>
                </div>
                <div className="flex items-center gap-2">
                  <span className="h-1.5 w-5 rounded-full bg-[#d5bd91]" />
                  <span className="h-1.5 w-1.5 rounded-full bg-white/45" />
                  <span className="h-1.5 w-1.5 rounded-full bg-white/45" />
                  <span className="h-1.5 w-1.5 rounded-full bg-white/45" />
                </div>
              </div>
            </section>

            {/* TELEMETRY STRIP */}
            <div className="grid grid-cols-3 gap-3">
              <Telemetry label="DATASETS TRACKED" value={String(datasets.data?.total ?? records.length)} icon={<Database size={14} />} />
              <Telemetry label="USABLE SAMPLES" value={imageCount.toLocaleString()} icon={<Activity size={14} />} />
              <Telemetry label="TRAINING STATE" value={trainingStatus.toUpperCase()} icon={<AudioWaveform size={14} />} />
            </div>
          </div>

          {/* RIGHT DISCOVERY RAIL */}
          <Panel className="flex flex-col overflow-hidden">
            <div className="border-b border-white/[0.08] p-4">
              <div className="flex items-center justify-between">
                <p className="eyebrow">FEATURED OBSERVATION</p>
                <Sparkles size={13} className="gold-text" />
              </div>
              <div className="planet-image relative mt-4 flex h-[165px] items-end overflow-hidden rounded-lg border border-white/10">
                <div className="relative z-10 p-3">
                  <p className="text-lg font-light text-white">Worlds beyond</p>
                  <p className="text-[10px] text-white/65">A universe of possibilities</p>
                </div>
              </div>
              <p className="mt-3 text-[10px] leading-5 text-[#92918b]">
                Visual imagery is illustrative; research observations are supplied by verified datasets.
              </p>
            </div>

            <div className="flex-1 p-4">
              <div className="mb-4 flex items-center justify-between">
                <p className="eyebrow">SURVEY MISSIONS</p>
                <Satellite size={14} className="gold-text" />
              </div>

              <div className="space-y-4">
                {[
                  ["Galaxy Zoo 2", "Morphology survey", "GZ2"],
                  ["Galaxy Zoo DESI", "Spectroscopic survey", "DESI"],
                  ["Hubble", "Deep field imaging", "HST"],
                  ["CANDELS", "Cosmic evolution", "COSMOS"]
                ].map(([name, detail, code], index) => (
                  <div key={name} className="flex items-center gap-3">
                    <div className="grid h-9 w-9 shrink-0 place-items-center rounded-lg border border-white/10 bg-white/[0.035] text-[9px] font-mono text-[#c7ad7b]">
                      {code}
                    </div>
                    <div className="min-w-0 flex-1">
                      <p className="truncate text-xs text-[#e2ded5]">{name}</p>
                      <p className="mt-1 truncate text-[9px] text-[#85847d]">{detail}</p>
                    </div>
                    <span className={`h-1.5 w-1.5 rounded-full ${index < 2 ? "bg-[#c7ad7b]" : "bg-[#77766f]"}`} />
                  </div>
                ))}
              </div>
              <p className="mt-4 border-t border-white/[0.08] pt-3 text-[9px] leading-5 text-[#77766f]">
                Survey entries are catalogue references, not confirmation of live remote availability.
              </p>
            </div>
          </Panel>
        </div>

        {/* LOWER RESEARCH CONSOLE */}
        <div className="grid gap-3 lg:grid-cols-[1.1fr_0.9fr_1.3fr]">

          {/* IMAGE OF THE DAY */}
          <Panel className="overflow-hidden p-4">
            <div className="mb-3 flex items-center justify-between">
              <p className="eyebrow">COSMIC IMAGE ARCHIVE</p>
              <ArrowUpRight size={14} className="text-[#a99b7e]" />
            </div>
            <div
              className="relative h-[145px] overflow-hidden rounded-lg border border-white/10"
              style={{
                backgroundImage: "linear-gradient(0deg,rgba(0,0,0,.72),transparent 65%),url(https://images.unsplash.com/photo-1534796636912-3b95b3ab5986?auto=format&fit=crop&w=1000&q=85)",
                backgroundPosition: "center",
                backgroundSize: "cover"
              }}
            >
              <div className="absolute bottom-3 left-3">
                <p className="text-sm text-white">Deep space collection</p>
                <p className="mt-1 text-[9px] text-white/65">ASTRONOMICAL VISUAL REFERENCE</p>
              </div>
            </div>
          </Panel>

          {/* EXPLORE CATALOGUE */}
          <Panel className="p-4">
            <p className="eyebrow mb-4">EXPLORE THE COSMOS</p>
            <div className="space-y-3">
              {[
                ["Planets", "Solar systems", "◉"],
                ["Moons", "Natural satellites", "◌"],
                ["Galaxies", "Cosmic structures", "✧"],
                ["Star fields", "Stellar populations", "⋆"]
              ].map(([name, detail, symbol]) => (
                <div key={name} className="flex items-center gap-3">
                  <span className="grid h-7 w-7 place-items-center rounded-md bg-[#c7ad7b]/[0.07] text-sm text-[#d2bb90]">
                    {symbol}
                  </span>
                  <div className="min-w-0">
                    <p className="text-xs text-[#e1ddd3]">{name}</p>
                    <p className="text-[9px] text-[#85847d]">{detail}</p>
                  </div>
                </div>
              ))}
            </div>
          </Panel>

          {/* RESEARCH TELEMETRY */}
          <Panel className="p-4">
            <div className="flex items-center justify-between">
              <p className="eyebrow">LIVE RESEARCH TELEMETRY</p>
              <span className="flex items-center gap-1.5 text-[9px] text-[#9a927f]">
                <span className="h-1.5 w-1.5 rounded-full bg-[#c7ad7b] animate-pulse-glow" />
                LOCAL STATUS
              </span>
            </div>

            <div className="mt-5 grid grid-cols-3 gap-3">
              <MiniStat label="API" value={backendOnline ? "ONLINE" : "PENDING"} />
              <MiniStat label="MODEL" value={model.data?.available ? "READY" : "PENDING"} />
              <MiniStat label="JOB" value={trainingStatus.toUpperCase()} />
            </div>

            <div className="my-5 telemetry-line" />

            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="text-xs text-[#e0dbd0]">Baseline training</p>
                <p className="mt-1 text-[9px] text-[#85847d]">
                  {training.data?.message ?? "Waiting for backend connection"}
                </p>
              </div>
              <Button
                size="sm"
                className="border border-[#c7ad7b]/35 bg-[#c7ad7b] text-[#171511] hover:bg-[#d8c49c]"
                disabled={
                  startTraining.isPending ||
                  training.data?.status === "running" ||
                  training.data?.status === "queued"
                }
                onClick={() => startTraining.mutate()}
              >
                <Play size={13} />
                {startTraining.isPending ? "Requesting..." : "Start training"}
              </Button>
            </div>
          </Panel>
        </div>

        {/* RESEARCH SCOPE / HONEST STATUS */}
        <div className="flex flex-wrap items-start gap-3 rounded-xl border border-[#c7ad7b]/15 bg-[#c7ad7b]/[0.035] p-4">
          <ShieldAlert size={17} className="mt-0.5 shrink-0 text-[#c7ad7b]" />
          <div className="min-w-0 flex-1">
            <p className="text-xs font-medium text-[#e3d8c2]">Research scope and transparency</p>
            <p className="mt-1 text-[10px] leading-5 text-[#99958b]">
              Federation currently targets a simulated multi-survey workflow on one computer.
              It does not imply institutional isolation or differential privacy. Decorative space imagery
              is not model output, and no unverified metrics are presented as experimental results.
            </p>
          </div>
          <Badge className="border border-[#c7ad7b]/20 bg-[#c7ad7b]/10 text-[9px] text-[#c7ad7b]">
            {demoMode ? "DEMO ENVIRONMENT" : "LIVE MODE SELECTED"}
          </Badge>
        </div>
      </div>
    </ResearchLayout>
  );
}

function MiniStat({ label, value }: { label: string; value: string }) {
  return (
    <div className="min-w-0">
      <p className="font-mono text-[8px] tracking-[0.13em] text-[#77766f]">{label}</p>
      <p className="mt-1 truncate text-[11px] font-medium text-[#d9d3c7]">{value}</p>
    </div>
  );
}

function Telemetry({
  label,
  value,
  icon
}: {
  label: string;
  value: string;
  icon: ReactNode;
}) {
  return (
    <div className="space-glass flex min-w-0 items-center justify-between gap-2 rounded-lg px-3 py-3 sm:px-4">
      <div className="min-w-0">
        <p className="truncate font-mono text-[8px] tracking-[0.12em] text-[#85847d]">{label}</p>
        <p className="mt-1 truncate text-sm font-medium text-[#e1d9c9]">{value}</p>
      </div>
      <span className="shrink-0 text-[#bca77f]">{icon}</span>
    </div>
  );
}

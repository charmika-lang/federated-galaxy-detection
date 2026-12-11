
import { useEffect, useState, type ReactNode } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import {
  ImageUp,
  AlertTriangle,
  Gauge,
  ScanLine,
  ShieldAlert,
  Telescope,
  Orbit,
  FileImage,
  Activity,
  Crosshair,
  Sparkles,
  Upload,
  Radio,
  CircleDot,
  ScanSearch,
  X,
  CheckCircle2
} from "lucide-react";
import { toast } from "sonner";
import ResearchLayout, { Panel, SectionHeading } from "@/components/ResearchLayout";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { apiGet, apiUpload } from "@/lib/api";
import type { AnalysisResponse, ModelStatus } from "@/lib/research";

export default function Analysis() {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [fileError, setFileError] = useState("");

  const model = useQuery({
    queryKey: ["model"],
    queryFn: () => apiGet<ModelStatus>("/models/status"),
    retry: false
  });

  useEffect(() => {
    if (!file) {
      setPreview(null);
      return;
    }

    const url = URL.createObjectURL(file);
    setPreview(url);

    return () => URL.revokeObjectURL(url);
  }, [file]);

  const analyze = useMutation({
    mutationFn: (selected: File) => {
      const form = new FormData();
      form.append("file", selected);
      return apiUpload<AnalysisResponse>("/analyze", form);
    },
    onSuccess: result => toast.success(result.message),
    onError: () => toast.error("Analysis is not available yet")
  });

  function handleFile(selected?: File) {
    if (!selected) return;

    if (!["image/jpeg", "image/png"].includes(selected.type)) {
      setFileError("Only JPG and PNG images are supported.");
      setFile(null);
      return;
    }

    if (selected.size > 10 * 1024 * 1024) {
      setFileError("Image must be smaller than 10 MB.");
      setFile(null);
      return;
    }

    setFileError("");
    setFile(selected);
    analyze.reset();
  }

  const result = analyze.data?.result;
  const checkpointReady = model.data?.available === true;

  return (
    <ResearchLayout
      eyebrow="02 / deep-space imaging laboratory"
      title="Galaxy Imaging Observatory"
      description="Inspect astronomical images, investigate morphology and examine model-backed signals from a single research workstation."
    >
      <div className="space-y-4 animate-fade-up">

        {/* OBSERVATORY STATUS */}
        <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-[#c7ad7b]/15 bg-[#c7ad7b]/[0.035] px-4 py-3">
          <div className="flex items-center gap-3">
            <Telescope size={17} className="text-[#c7ad7b]" />
            <div>
              <p className="eyebrow">IMAGING STATION 01</p>
              <p className="mt-1 text-[10px] text-[#96958e]">
                Galaxy morphology inspection and visual analysis
              </p>
            </div>
          </div>
          <div className="flex items-center gap-2 text-[10px] text-[#99958b]">
            <span className={`h-1.5 w-1.5 rounded-full ${checkpointReady ? "bg-emerald-400" : "bg-amber-400"}`} />
            {checkpointReady ? "MODEL AVAILABLE" : "MODEL STANDBY"}
          </div>
        </div>

        {/* MAIN WORKSTATION */}
        <div className="grid gap-4 xl:grid-cols-[minmax(0,1.65fr)_minmax(300px,0.8fr)]">

          {/* IMAGE OBSERVATION AREA */}
          <Panel className="overflow-hidden">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-white/[0.08] px-4 py-3">
              <div className="flex items-center gap-2">
                <ScanSearch size={15} className="text-[#c7ad7b]" />
                <span className="eyebrow">OBSERVATION VIEWER</span>
              </div>
              <div className="flex items-center gap-2">
                <Badge className="border border-white/10 bg-white/[0.04] text-[9px] text-[#c5bda9]">
                  {file ? "IMAGE LOADED" : "AWAITING INPUT"}
                </Badge>
                <span className="font-mono text-[9px] text-[#77766f]">IMG / 001</span>
              </div>
            </div>

            <div className="relative flex min-h-[350px] items-center justify-center overflow-hidden bg-[#080a0d] p-5 sm:min-h-[475px]">
              <div className="pointer-events-none absolute inset-0 astro-grid opacity-40" />

              {/* Decorative orbital guides */}
              <div className="pointer-events-none absolute left-1/2 top-1/2 h-[240px] w-[240px] -translate-x-1/2 -translate-y-1/2 rounded-full border border-[#c7ad7b]/10 sm:h-[350px] sm:w-[350px]">
                <div className="absolute inset-[-25px] rounded-full border border-white/[0.06]" />
                <div className="absolute inset-[-55px] rounded-full border border-white/[0.035]" />
              </div>

              {preview ? (
                <div className="relative z-10 flex h-full w-full items-center justify-center">
                  <img
                    src={preview}
                    alt="Selected galaxy observation"
                    className="max-h-[430px] max-w-full rounded-lg object-contain shadow-[0_0_60px_rgba(199,173,123,0.09)]"
                  />
                  <div className="pointer-events-none absolute inset-0">
                    <div className="absolute left-0 top-0 h-8 w-8 border-l border-t border-[#c7ad7b]/70" />
                    <div className="absolute right-0 top-0 h-8 w-8 border-r border-t border-[#c7ad7b]/70" />
                    <div className="absolute bottom-0 left-0 h-8 w-8 border-b border-l border-[#c7ad7b]/70" />
                    <div className="absolute bottom-0 right-0 h-8 w-8 border-b border-r border-[#c7ad7b]/70" />
                  </div>
                </div>
              ) : (
                <div className="relative z-10 max-w-sm text-center">
                  <div className="relative mx-auto mb-6 grid h-32 w-32 place-items-center rounded-full border border-[#c7ad7b]/20 bg-[#c7ad7b]/[0.035]">
                    <div className="absolute inset-3 rounded-full border border-white/[0.07]" />
                    <div className="absolute inset-[-12px] rounded-full border border-dashed border-[#c7ad7b]/15 animate-orbit" />
                    <Orbit size={43} strokeWidth={0.8} className="text-[#c7ad7b]" />
                    <span className="absolute right-2 top-7 h-2 w-2 rounded-full bg-[#d7c298] shadow-[0_0_12px_3px_rgba(215,194,152,0.35)]" />
                  </div>
                  <p className="eyebrow">OBSERVATION WINDOW</p>
                  <h2 className="mt-3 text-2xl font-light text-[#e9e4d9]">
                    Awaiting your
                    <span className="gold-text italic"> galaxy.</span>
                  </h2>
                  <p className="mx-auto mt-3 max-w-xs text-xs leading-6 text-[#85847d]">
                    Upload an astronomical image to begin visual inspection and model-backed analysis.
                  </p>
                  <p className="mt-5 font-mono text-[9px] tracking-[0.16em] text-[#6f6d67]">
                    JPG / PNG · MAXIMUM 10 MB
                  </p>
                </div>
              )}

              {file && (
                <div className="absolute bottom-3 left-3 right-3 z-20 flex flex-wrap items-center justify-between gap-2 rounded-lg border border-white/10 bg-black/65 px-3 py-2 backdrop-blur-lg">
                  <div className="flex min-w-0 items-center gap-2">
                    <FileImage size={14} className="shrink-0 text-[#c7ad7b]" />
                    <span className="truncate text-[10px] text-[#e5dfd2]">{file.name}</span>
                  </div>
                  <button
                    type="button"
                    onClick={() => {
                      setFile(null);
                      setFileError("");
                      analyze.reset();
                    }}
                    className="rounded-md p-1 text-[#a9a49a] hover:bg-white/10 hover:text-white"
                    aria-label="Remove selected image"
                  >
                    <X size={14} />
                  </button>
                </div>
              )}
            </div>

            {/* IMAGE FOOTER */}
            <div className="flex flex-wrap items-center justify-between gap-3 border-t border-white/[0.08] px-4 py-3">
              <div className="flex items-center gap-2 text-[9px] text-[#85847d]">
                <Crosshair size={13} className="text-[#c7ad7b]" />
                VISUAL INSPECTION MODE
              </div>
              <span className="font-mono text-[9px] text-[#77766f]">
                {file ? `${(file.size / (1024 * 1024)).toFixed(2)} MB` : "NO IMAGE SELECTED"}
              </span>
            </div>
          </Panel>

          {/* INSPECTION CONSOLE */}
          <div className="space-y-4">
            <Panel className="p-5">
              <SectionHeading label="Image acquisition" detail="INPUT CONSOLE" />

              <label className="group flex min-h-[165px] cursor-pointer flex-col items-center justify-center rounded-lg border border-dashed border-[#c7ad7b]/30 bg-[#c7ad7b]/[0.035] p-5 text-center transition hover:border-[#c7ad7b]/70 hover:bg-[#c7ad7b]/[0.07]">
                <div className="mb-3 grid h-11 w-11 place-items-center rounded-full border border-[#c7ad7b]/25 bg-[#c7ad7b]/[0.07] text-[#c7ad7b] transition group-hover:scale-105">
                  <ImageUp size={20} />
                </div>
                <p className="text-xs text-[#e2ddd2]">
                  {file ? "Replace observation image" : "Upload galaxy image"}
                </p>
                <p className="mt-2 text-[10px] text-[#85847d]">
                  Browse JPG or PNG files
                </p>
                <input
                  type="file"
                  accept="image/jpeg,image/png"
                  className="sr-only"
                  onChange={event => handleFile(event.target.files?.[0])}
                />
              </label>

              {fileError && (
                <p className="mt-3 text-xs text-red-300">{fileError}</p>
              )}

              <Button
                className="mt-4 w-full border border-[#c7ad7b]/35 bg-[#c7ad7b] text-[#171511] hover:bg-[#d8c49c]"
                disabled={!file || analyze.isPending || !checkpointReady}
                onClick={() => file && analyze.mutate(file)}
              >
                {analyze.isPending ? (
                  <>
                    <Activity size={14} className="animate-pulse" />
                    Processing observation...
                  </>
                ) : (
                  <>
                    <ScanLine size={14} />
                    Run model analysis
                  </>
                )}
              </Button>

              {!checkpointReady && (
                <p className="mt-3 text-[10px] leading-5 text-[#a69b83]">
                  A compatible trained checkpoint is required before model analysis can run.
                </p>
              )}

              {checkpointReady && (
                <p className="mt-3 flex items-center gap-2 text-[10px] text-emerald-300/80">
                  <CheckCircle2 size={12} />
                  Model checkpoint reported available.
                </p>
              )}
            </Panel>

            <Panel className="p-5">
              <SectionHeading label="Instrument status" detail="MODEL TELEMETRY" />

              <div className="space-y-4">
                <StatusRow
                  icon={<Radio size={14} />}
                  label="Model checkpoint"
                  value={checkpointReady ? "Available" : "Not ready"}
                  ready={checkpointReady}
                />
                <StatusRow
                  icon={<Activity size={14} />}
                  label="Analysis service"
                  value={model.isError ? "Unavailable" : "Status pending"}
                  ready={false}
                />
                <StatusRow
                  icon={<ShieldAlert size={14} />}
                  label="Uncertainty assessment"
                  value="Awaiting analysis"
                  ready={false}
                />
              </div>

              <div className="mt-5 border-t border-white/[0.08] pt-4">
                <p className="eyebrow">MODEL INFORMATION</p>
                <p className="mt-2 text-[10px] leading-5 text-[#929087]">
                  {model.data?.message ?? "Waiting for model status from the research backend."}
                </p>
              </div>
            </Panel>
          </div>
        </div>

        {/* SCIENTIFIC OUTPUTS */}
        <div className="grid gap-4 lg:grid-cols-[1fr_1fr]">
          <Panel className="p-5">
            <SectionHeading label="Scientific signal inspection" detail="MODEL OUTPUTS" />

            <div className="grid grid-cols-2 gap-3">
              <Metric icon={<Gauge />} label="Morphology" />
              <Metric icon={<ScanLine />} label="Feature distance" />
              <Metric icon={<Activity />} label="Predictive entropy" />
              <Metric icon={<ShieldAlert />} label="Image quality" />
            </div>

            <p className="mt-4 text-[10px] leading-5 text-[#85847d]">
              These indicators remain unreported until the backend returns verified values.
            </p>
          </Panel>

          <Panel className="p-5">
            <SectionHeading label="Analysis report" detail="OBSERVATION OUTPUT" />

            {result ? (
              <pre className="max-h-[270px] overflow-auto rounded-lg border border-white/[0.08] bg-black/35 p-4 font-mono text-[10px] leading-5 text-[#d8c9a8] research-scrollbar">
                {JSON.stringify(result, null, 2)}
              </pre>
            ) : (
              <div className="flex min-h-[170px] flex-col items-center justify-center rounded-lg border border-dashed border-white/10 bg-black/15 p-5 text-center">
                <Sparkles size={22} className="text-[#a9946e]" />
                <p className="mt-3 text-xs text-[#d8d1c4]">No observation report yet</p>
                <p className="mt-2 max-w-xs text-[10px] leading-5 text-[#85847d]">
                  Upload an image and run an analysis with a compatible model to populate this report.
                </p>
              </div>
            )}
          </Panel>
        </div>

        {/* RESEARCH DISCLAIMER */}
        <div className="flex items-start gap-3 rounded-xl border border-[#c7ad7b]/15 bg-[#c7ad7b]/[0.035] p-4">
          <AlertTriangle size={16} className="mt-0.5 shrink-0 text-[#c7ad7b]" />
          <div>
            <p className="text-xs text-[#e1d7c4]">Scientific interpretation</p>
            <p className="mt-1 text-[10px] leading-5 text-[#99958b]">
              Anomaly score, predictive uncertainty and image quality are separate signals.
              A poor-quality image is not automatically an astronomical anomaly.
              Decorative orbital elements are interface graphics, not measured astronomical data.
            </p>
          </div>
        </div>
      </div>
    </ResearchLayout>
  );
}

function Metric({ icon, label }: { icon: ReactNode; label: string }) {
  return (
    <div className="rounded-lg border border-white/[0.09] bg-black/20 p-4 transition hover:border-[#c7ad7b]/25">
      <div className="text-[#c7ad7b]">{icon}</div>
      <p className="mt-3 text-[10px] text-[#aaa69b]">{label}</p>
      <p className="mt-2 text-xs text-[#77766f]">Not yet evaluated</p>
    </div>
  );
}

function StatusRow({
  icon,
  label,
  value,
  ready
}: {
  icon: ReactNode;
  label: string;
  value: string;
  ready: boolean;
}) {
  return (
    <div className="flex items-center justify-between gap-3">
      <div className="flex items-center gap-2 text-[11px] text-[#bdb8ad]">
        <span className="text-[#bba57e]">{icon}</span>
        {label}
      </div>
      <span className={`text-[10px] ${ready ? "text-emerald-300" : "text-[#a99b7e]"}`}>
        {value}
      </span>
    </div>
  );
}

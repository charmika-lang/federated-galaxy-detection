
import { useQuery } from "@tanstack/react-query";
import { Radar, ShieldAlert } from "lucide-react";
import ResearchLayout, { Panel, SectionHeading } from "@/components/ResearchLayout";
import { Badge } from "@/components/ui/badge";
import { apiGet } from "@/lib/api";
import type { AnomalyCandidate } from "@/lib/research";

export default function Anomalies() {
  const candidates = useQuery({
    queryKey: ["anomalies"],
    queryFn: () => apiGet<AnomalyCandidate[]>("/anomalies"),
    retry: false
  });

  return (
    <ResearchLayout
      eyebrow="03 / anomaly explorer"
      title="Rank unusual patterns, not scientific conclusions."
      description="Explore candidate galaxy images ranked by feature distance after the anomaly pipeline has been executed."
    >
      <Panel className="p-6">
        <div className="flex items-center justify-between gap-3">
          <SectionHeading
            label="Candidate queue"
            detail={`${candidates.data?.length ?? 0} candidates`}
          />
          <Badge variant="outline">Research review</Badge>
        </div>

        {candidates.isError && (
          <p className="mb-4 text-xs text-amber-300">
            The live candidate API is unavailable.
          </p>
        )}

        {candidates.data && candidates.data.length > 0 ? (
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {candidates.data.map(candidate => (
              <div
                key={candidate.id}
                className="rounded-lg border border-[#1E2C4A] bg-[#070B14] p-4"
              >
                <div className="flex justify-between">
                  <span className="text-sky-300">
                    {candidate.anomaly_score.toFixed(3)}
                  </span>
                  <Badge variant="outline">{candidate.quality_status}</Badge>
                </div>
                <p className="mt-4 text-sm">{candidate.predicted_morphology}</p>
                <p className="mt-2 text-xs text-slate-500">
                  {candidate.source}
                </p>
                <p className="mt-2 text-xs text-slate-500">
                  Entropy: {candidate.uncertainty_entropy.toFixed(3)}
                </p>
              </div>
            ))}
          </div>
        ) : (
          <div className="grid min-h-64 place-items-center rounded-xl border border-dashed border-[#1E2C4A] p-8 text-center">
            <div>
              <Radar size={32} className="mx-auto text-sky-300" />
              <h3 className="mt-4 font-semibold">No real candidates recorded</h3>
              <p className="mt-2 max-w-md text-xs leading-6 text-slate-500">
                The anomaly detection and feature-statistics pipelines must run before
                candidates can be ranked. This page will not invent anomaly results.
              </p>
            </div>
          </div>
        )}
      </Panel>

      <div className="mt-6 grid gap-6 lg:grid-cols-2">
        <Panel className="p-5">
          <SectionHeading label="Scoring protocol" />
          <Protocol label="Feature distance" value="Diagonal Mahalanobis" />
          <Protocol label="Threshold" value="Pending validation calibration" />
          <Protocol label="Uncertainty" value="Predictive entropy" />
          <Protocol label="Quality gate" value="Blur, contrast and clipping" />
        </Panel>

        <Panel className="p-5">
          <SectionHeading label="Scientific interpretation" />
          <div className="flex gap-3">
            <ShieldAlert className="shrink-0 text-amber-300" />
            <p className="text-xs leading-6 text-slate-400">
              Anomaly scores indicate unusual patterns relative to the reference
              distribution. They do not establish a new astronomical discovery.
              Expert review and external validation are required.
            </p>
          </div>
        </Panel>
      </div>
    </ResearchLayout>
  );
}

function Protocol({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex justify-between gap-4 border-b border-[#1E2C4A] py-3 text-sm">
      <span className="text-slate-300">{label}</span>
      <span className="text-right text-xs text-slate-500">{value}</span>
    </div>
  );
}

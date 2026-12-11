
import { useQuery } from "@tanstack/react-query";
import { apiGet, apiPost } from "@/lib/api";
import { Panel, SectionHeading } from "@/components/ResearchLayout";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";

export default function Datasets() {
  const datasets = useQuery({
    queryKey: ["datasets-status"],
    queryFn: () => apiGet<any>("/datasets/status"),
  });

  const audit = useQuery({
    queryKey: ["datasets-audit"],
    queryFn: () => apiGet<any>("/datasets/audit"),
  });

  const auditMutation = useQuery({
    queryKey: ["dataset-audit-action"],
    queryFn: async () => null,
    enabled: false,
  });

  const datasetList = Array.isArray(datasets.data)
    ? datasets.data
    : datasets.data?.datasets ?? [];

  const auditData = audit.data?.results ?? audit.data;

  return (
    <div className="space-y-6">
      <SectionHeading
  label="Datasets"
  detail="DATA MANAGEMENT — Inspect dataset availability, metadata and licensing information."
/>

      <Panel>
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="font-semibold">Dataset audit</h3>
            <p className="mt-1 text-sm text-muted-foreground">
              Review dataset metadata and repository access information.
            </p>
          </div>
          <Badge>Metadata review</Badge>
        </div>

        <div className="mt-4">
          {audit.isLoading ? (
            <p className="text-sm text-muted-foreground">Loading audit...</p>
          ) : audit.isError ? (
            <p className="text-sm text-muted-foreground">
              Audit information is not available yet.
            </p>
          ) : (
            <pre className="max-h-64 overflow-auto rounded-lg bg-muted p-3 text-xs">
              {JSON.stringify(auditData ?? {}, null, 2)}
            </pre>
          )}
        </div>
      </Panel>

      <Panel>
        <h3 className="mb-4 font-semibold">Available datasets</h3>

        {datasets.isLoading ? (
          <p className="text-sm text-muted-foreground">Loading datasets...</p>
        ) : datasets.isError ? (
          <p className="text-sm text-muted-foreground">
            Dataset information is currently unavailable.
          </p>
        ) : datasetList.length === 0 ? (
          <p className="text-sm text-muted-foreground">
            No dataset records have been returned by the backend yet.
          </p>
        ) : (
          <div className="space-y-3">
            {datasetList.map((dataset: any, index: number) => (
              <div
                key={dataset.dataset_id ?? dataset.id ?? index}
                className="rounded-lg border border-border p-4"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <p className="font-medium">
                    {dataset.name ?? dataset.dataset_id ?? `Dataset ${index + 1}`}
                  </p>
                  <Badge>{dataset.status ?? "Not audited"}</Badge>
                </div>

                <p className="mt-2 text-sm text-muted-foreground">
                  {dataset.description ?? dataset.dataset_id ?? "No description available."}
                </p>

                <p className="mt-2 text-xs text-muted-foreground">
                  License: {dataset.license ?? "Not verified — inspect repository card"}
                </p>
              </div>
            ))}
          </div>
        )}
      </Panel>
    </div>
  );
}

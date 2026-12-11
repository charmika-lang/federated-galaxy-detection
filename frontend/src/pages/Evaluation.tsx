
import { useQuery } from "@tanstack/react-query";
import { apiGet } from "@/lib/api";
import { Panel, SectionHeading } from "@/components/ResearchLayout";
import { Badge } from "@/components/ui/badge";

export default function Evaluation() {
  const evaluation = useQuery({
    queryKey: ["evaluation"],
    queryFn: () => apiGet<any>("/evaluation"),
  });

  const result = evaluation.data?.results ?? evaluation.data;

  const metrics = [
    ["Accuracy", result?.accuracy],
    ["Balanced accuracy", result?.balanced_accuracy],
    ["Macro F1", result?.macro_f1],
    ["Precision", result?.precision],
    ["Recall", result?.recall],
  ];

  return (
    <div className="space-y-6">
      <SectionHeading
  label="Evaluation"
  detail="MODEL VALIDATION — Review model performance on held-out evaluation data."
/>

      <Panel>
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="font-semibold">External evaluation</h3>
            <p className="mt-1 text-sm text-muted-foreground">
              The Galaxy Zoo Euclid dataset is reserved for external
              evaluation and must not be used for training or calibration.
            </p>
          </div>
          <Badge>Held-out dataset</Badge>
        </div>
      </Panel>

      <Panel>
        <h3 className="mb-4 font-semibold">Evaluation metrics</h3>

        {evaluation.isLoading ? (
          <p className="text-sm text-muted-foreground">
            Loading evaluation results...
          </p>
        ) : evaluation.isError ? (
          <p className="text-sm text-muted-foreground">
            Evaluation results are currently unavailable.
          </p>
        ) : !result || !metrics.some(([, value]) => value !== undefined && value !== null) ? (
          <p className="text-sm text-muted-foreground">
            No verified evaluation results are available yet. Metrics will
            appear here after the evaluation pipeline has been run.
          </p>
        ) : (
          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {metrics.map(([label, value]) => (
              <div key={label as string} className="rounded-lg border border-border p-4">
                <p className="text-sm text-muted-foreground">{label}</p>
                <p className="mt-2 text-2xl font-semibold">
                  {value === undefined || value === null
                    ? "—"
                    : typeof value === "number"
                      ? value.toFixed(4)
                      : String(value)}
                </p>
              </div>
            ))}
          </div>
        )}
      </Panel>

      <Panel>
        <h3 className="font-semibold">Evaluation protocol</h3>
        <ul className="mt-3 list-disc space-y-2 pl-5 text-sm text-muted-foreground">
          <li>Keep external evaluation data separate from training.</li>
          <li>Report the number of evaluated samples and class distribution.</li>
          <li>Report accuracy, balanced accuracy and macro F1.</li>
          <li>Document the evaluation split and preprocessing procedure.</li>
        </ul>
      </Panel>
    </div>
  );
}

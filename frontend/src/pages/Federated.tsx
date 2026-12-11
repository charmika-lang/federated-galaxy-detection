
import { useQuery } from "@tanstack/react-query";
import { apiGet } from "@/lib/api";
import { Panel, SectionHeading } from "@/components/ResearchLayout";
import { Badge } from "@/components/ui/badge";

export default function Federated() {
  const clients = useQuery({
    queryKey: ["federated-clients"],
    queryFn: () => apiGet<any>("/federated/clients"),
  });

  const history = useQuery({
    queryKey: ["federated-history"],
    queryFn: () => apiGet<any>("/federated/history"),
  });

  const clientList = Array.isArray(clients.data)
    ? clients.data
    : clients.data?.clients ?? [];

  const rounds = Array.isArray(history.data)
    ? history.data
    : history.data?.rounds ?? [];

  return (
    <div className="space-y-6">
      <SectionHeading
  label="Federated Training"
  detail="DISTRIBUTED LEARNING — Monitor participating datasets, client status and federated training rounds."
      />

      <Panel>
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="font-semibold">Federation architecture</h3>
            <p className="mt-1 text-sm text-muted-foreground">
              Current implementation uses a single-machine simulation.
              It does not represent institutionally isolated clients.
            </p>
          </div>
          <Badge>Simulation</Badge>
        </div>
      </Panel>

      <Panel>
        <h3 className="mb-4 font-semibold">Federated clients</h3>

        {clients.isLoading ? (
          <p className="text-sm text-muted-foreground">Loading clients...</p>
        ) : clients.isError ? (
          <p className="text-sm text-muted-foreground">
            Client information is currently unavailable.
          </p>
        ) : clientList.length === 0 ? (
          <p className="text-sm text-muted-foreground">
            No client records are available yet.
          </p>
        ) : (
          <div className="space-y-3">
            {clientList.map((client: any, index: number) => (
              <div
                key={client.client_id ?? client.id ?? index}
                className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-border p-3"
              >
                <div>
                  <p className="font-medium">
                    {client.name ?? client.client_id ?? `Client ${index + 1}`}
                  </p>
                  <p className="text-xs text-muted-foreground">
                    {client.dataset_id ?? client.dataset ?? "Dataset not specified"}
                  </p>
                </div>
                <Badge>{client.status ?? "Registered"}</Badge>
              </div>
            ))}
          </div>
        )}
      </Panel>

      <Panel>
        <h3 className="mb-4 font-semibold">Training round history</h3>

        {history.isLoading ? (
          <p className="text-sm text-muted-foreground">Loading history...</p>
        ) : history.isError ? (
          <p className="text-sm text-muted-foreground">
            Training history is currently unavailable.
          </p>
        ) : rounds.length === 0 ? (
          <p className="text-sm text-muted-foreground">
            No completed federated rounds are available yet.
          </p>
        ) : (
          <div className="space-y-3">
            {rounds.map((round: any, index: number) => (
              <div
                key={round.round ?? round.id ?? index}
                className="rounded-lg border border-border p-3"
              >
                <p className="font-medium">
                  Round {round.round ?? index + 1}
                </p>
                <p className="mt-1 text-sm text-muted-foreground">
                  {round.status ?? "Completed"}
                </p>
              </div>
            ))}
          </div>
        )}
      </Panel>
    </div>
  );
}

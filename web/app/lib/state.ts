export type Stage = "reason" | "guard" | "earn" | "spend" | "reinvest";
export type Verdict = "allow" | "deny" | "earned" | "spent" | "info";

export interface AgentEvent {
  ts: string;
  stage: Stage;
  actor: string;
  verdict: Verdict;
  detail: string;
  amount_cents: number;
}

export interface AgentState {
  business: string;
  updated_at: string;
  model: { reasoning: string; safety: string };
  policy: {
    per_action_cap_cents: number;
    per_run_cap_cents: number;
    allowed_providers: string[];
  };
  ledger: {
    earned_cents: number;
    spent_cents: number;
    net_cents: number;
    solvent: boolean;
    reinvestable_cents: number;
  };
  events: AgentEvent[];
}

export function usd(cents: number): string {
  const dollars = (cents ?? 0) / 100;
  return dollars.toLocaleString("en-US", {
    style: "currency",
    currency: "USD",
  });
}

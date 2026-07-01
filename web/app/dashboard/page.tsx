"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { AgentState, AgentEvent, usd } from "../lib/state";

type ApiResp = { ok: boolean; reason?: string; state: AgentState | null };

function StatCard({
  label,
  value,
  tone = "neutral",
}: {
  label: string;
  value: string;
  tone?: "neutral" | "pos" | "neg";
}) {
  const color =
    tone === "pos"
      ? "text-accent"
      : tone === "neg"
        ? "text-danger"
        : "text-white";
  return (
    <div className="rounded-xl border border-white/10 bg-panel p-6">
      <div className="text-xs font-semibold uppercase tracking-widest text-white/40">
        {label}
      </div>
      <div className={`mt-2 font-mono text-3xl font-bold sm:text-4xl ${color}`}>
        {value}
      </div>
    </div>
  );
}

const stageColor: Record<string, string> = {
  reason: "text-white/70",
  guard: "text-white/70",
  earn: "text-accent",
  spend: "text-white/80",
  reinvest: "text-accent",
};

function EventRow({ ev }: { ev: AgentEvent }) {
  const deny = ev.verdict === "deny";
  const earn = ev.verdict === "earned" || ev.stage === "earn";
  const rowColor = deny
    ? "text-danger"
    : earn
      ? "text-accent"
      : "text-white/70";
  const time = (() => {
    try {
      return new Date(ev.ts).toLocaleTimeString("en-US", { hour12: false });
    } catch {
      return ev.ts;
    }
  })();
  return (
    <div className="flex items-start gap-3 border-b border-white/5 px-4 py-2.5 font-mono text-xs">
      <span className="shrink-0 text-white/30">{time}</span>
      <span
        className={`w-16 shrink-0 uppercase ${stageColor[ev.stage] ?? "text-white/60"}`}
      >
        {ev.stage}
      </span>
      <span className="w-20 shrink-0 text-white/40">{ev.actor}</span>
      <span className={`flex-1 ${rowColor}`}>{ev.detail}</span>
      {ev.amount_cents ? (
        <span className={`shrink-0 tabular-nums ${rowColor}`}>
          {usd(ev.amount_cents)}
        </span>
      ) : null}
    </div>
  );
}

export default function Dashboard() {
  const [resp, setResp] = useState<ApiResp | null>(null);
  const [failed, setFailed] = useState(false);

  useEffect(() => {
    let alive = true;
    async function poll() {
      try {
        const r = await fetch("/status.json", { cache: "no-store" });
        const raw = await r.json();
        const j: ApiResp = raw.state ? raw : { ok: true, state: raw };
        if (alive) {
          setResp(j);
          setFailed(false);
        }
      } catch {
        if (alive) setFailed(true);
      }
    }
    poll();
    const id = setInterval(poll, 2000);
    return () => {
      alive = false;
      clearInterval(id);
    };
  }, []);

  const state = resp?.state ?? null;
  const waiting = !state;

  return (
    <main className="mx-auto max-w-5xl px-6 py-10">
      {/* Header */}
      <div className="mb-8 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-2">
          <span className="h-2.5 w-2.5 rounded-full bg-accent shadow-[0_0_12px_#00E599]" />
          <span className="font-mono text-sm font-semibold">
            Agent<span className="text-accent">CFO</span>
          </span>
        </Link>
        <div className="flex items-center gap-2 font-mono text-xs text-white/40">
          <span
            className={`h-1.5 w-1.5 rounded-full ${
              waiting ? "bg-white/30" : "animate-pulse bg-accent"
            }`}
          />
          {failed
            ? "connection lost"
            : waiting
              ? "waiting for agent…"
              : `updated ${
                  (() => {
                    try {
                      return new Date(state.updated_at).toLocaleTimeString(
                        "en-US",
                        { hour12: false }
                      );
                    } catch {
                      return state.updated_at;
                    }
                  })()
                }`}
        </div>
      </div>

      {waiting ? (
        <div className="flex min-h-[50vh] flex-col items-center justify-center rounded-2xl border border-dashed border-white/15 bg-panel/40 text-center">
          <div className="mb-4 h-3 w-3 animate-pulse rounded-full bg-accent" />
          <h2 className="font-mono text-lg text-white/70">
            Waiting for agent…
          </h2>
          <p className="mt-2 max-w-sm text-sm text-white/40">
            No state has been published yet. The dashboard will come alive the
            moment the agent writes its first ledger entry.
          </p>
        </div>
      ) : (
        <>
          {/* P&L */}
          <div className="grid gap-4 sm:grid-cols-3">
            <StatCard label="Earned" value={usd(state.ledger.earned_cents)} tone="pos" />
            <StatCard label="Spent" value={usd(state.ledger.spent_cents)} />
            <StatCard
              label="Net"
              value={usd(state.ledger.net_cents)}
              tone={state.ledger.net_cents >= 0 ? "pos" : "neg"}
            />
          </div>

          {/* Status + models + policy */}
          <div className="mt-4 grid gap-4 lg:grid-cols-3">
            {/* Status */}
            <div className="rounded-xl border border-white/10 bg-panel p-6">
              <div className="text-xs font-semibold uppercase tracking-widest text-white/40">
                Status
              </div>
              <div className="mt-3 flex flex-col gap-2">
                <span
                  className={`inline-flex w-fit items-center gap-2 rounded-full px-3 py-1 text-xs font-semibold ${
                    state.ledger.solvent
                      ? "bg-accent/15 text-accent"
                      : "bg-danger/15 text-danger"
                  }`}
                >
                  <span className="h-1.5 w-1.5 rounded-full bg-current" />
                  {state.ledger.solvent ? "SOLVENT" : "INSOLVENT"}
                </span>
                <span
                  className={`inline-flex w-fit items-center gap-2 rounded-full px-3 py-1 text-xs font-semibold ${
                    state.ledger.net_cents >= 0
                      ? "bg-accent/15 text-accent"
                      : "bg-white/10 text-white/60"
                  }`}
                >
                  {state.ledger.net_cents >= 0 ? "NET-POSITIVE" : "NET-NEGATIVE"}
                </span>
                <div className="mt-2 font-mono text-xs text-white/50">
                  Reinvestable:{" "}
                  <span className="text-white/80">
                    {usd(state.ledger.reinvestable_cents)}
                  </span>
                </div>
              </div>
            </div>

            {/* Models */}
            <div className="rounded-xl border border-white/10 bg-panel p-6">
              <div className="text-xs font-semibold uppercase tracking-widest text-white/40">
                Active models
              </div>
              <div className="mt-3 space-y-3 font-mono text-xs">
                <div>
                  <div className="text-white/40">reasoning</div>
                  <div className="break-all text-accent">
                    {state.model.reasoning}
                  </div>
                </div>
                <div>
                  <div className="text-white/40">safety</div>
                  <div className="break-all text-white/80">
                    {state.model.safety}
                  </div>
                </div>
              </div>
            </div>

            {/* Policy */}
            <div className="rounded-xl border border-white/10 bg-panel p-6">
              <div className="text-xs font-semibold uppercase tracking-widest text-white/40">
                Policy caps
              </div>
              <div className="mt-3 space-y-2 font-mono text-xs">
                <div className="flex justify-between">
                  <span className="text-white/40">per-action</span>
                  <span className="text-white/80">
                    {usd(state.policy.per_action_cap_cents)}
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-white/40">per-run</span>
                  <span className="text-white/80">
                    {usd(state.policy.per_run_cap_cents)}
                  </span>
                </div>
                <div className="pt-1">
                  <div className="text-white/40">allowed providers</div>
                  <div className="mt-1 flex flex-wrap gap-1">
                    {state.policy.allowed_providers.map((p) => (
                      <span
                        key={p}
                        className="rounded border border-white/10 bg-base px-1.5 py-0.5 text-white/70"
                      >
                        {p}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </div>

          {/* Event feed */}
          <div className="mt-4 rounded-xl border border-white/10 bg-panel">
            <div className="flex items-center justify-between border-b border-white/10 px-4 py-3">
              <span className="text-xs font-semibold uppercase tracking-widest text-white/40">
                Live event feed
              </span>
              <span className="font-mono text-xs text-white/30">
                {state.events.length} events
              </span>
            </div>
            <div className="max-h-[420px] overflow-y-auto">
              {state.events.length === 0 ? (
                <div className="px-4 py-10 text-center font-mono text-xs text-white/30">
                  No events yet — the agent hasn&rsquo;t acted.
                </div>
              ) : (
                [...state.events]
                  .slice()
                  .reverse()
                  .map((ev, i) => <EventRow key={`${ev.ts}-${i}`} ev={ev} />)
              )}
            </div>
          </div>
        </>
      )}
    </main>
  );
}

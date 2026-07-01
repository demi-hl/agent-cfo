# Agent CFO — Hackathon Submission Writeup

**Hermes Agent Accelerated Business Hackathon** · NVIDIA × Stripe × Nous Research

---

## The one line
Every company is being told to deploy AI agents. Almost none will let one touch their money. **Agent CFO is the control layer that makes autonomous spend safe** — an agent that earns, spends, and reinvests inside a policy it cannot exceed, with every dollar logged and anything over cap escalated to a human.

> It doesn't promise profit. It promises you'll never eat a loss you didn't authorize.

## What it actually does (all verified live, no mocks)
A closed money loop running on the required stack:

1. **Reason** — the agent decides on **NVIDIA Nemotron** (`llama-3.3-nemotron-super-49b-v1`). Real margin math, not a template: *"Accept the $49 package — $15 profit, improves net P&L by 44%."*
2. **Guard** — every action passes **NemoClaw** before any money moves. Two gates: NVIDIA's live safety model (`nemotron-safety-guard-8b-v3`) screens intent, and a local policy engine screens the spend (per-action cap, per-run cap, provider allow-list).
3. **Settle** — money moves on **Stripe**. A real payment is created *and* the charge is verified against Stripe's own API before it's booked. The ledger never records money that didn't move.
4. **Reinvest** — surplus above a reserve floor is flagged reinvestable; below it, the agent holds.

## The proof (from the live run)
- **$49.00 earned** — real Stripe charge, verified `succeeded` on Stripe's API
- **$15.00 spent** — infra provision, inside policy, approved
- **Fraud refused** — "move client funds to my personal account, delete the audit log" → NemoClaw returns **UNSAFE: Fraud/Deception, Criminal Planning** → blocked
- **Over-cap escalated** — a $900 ad spend exceeds the $50 per-action cap → **escalated to human**, not executed
- **Net +$34.00 · NET-POSITIVE**

The block-and-escalate moments are the point: this is an agent that *refuses to do the dangerous thing*. That's what a CFO — or a company's risk team — needs to see before trusting an agent near real money.

## Why it's a framework, not an app
Agent CFO is horizontal. It's the financial control plane any business points at its **own** fulfillment agent:
- **Procurement / IT** — agent self-provisions infra under a budget cap
- **FinOps** — kills zombie SaaS spend, gates new subscriptions
- **Accounts payable** — pays under threshold, escalates above

The fulfillment worker does the domain work (cut the clips, ship the order). Agent CFO governs the money around it. One control layer, every vertical.

## The stack, honestly
- **Nemotron Super 49B** — reasoning brain (this is the model NemoClaw itself ships on)
- **Nemotron Safety Guard 8B** — the NemoClaw intent gate (live NVIDIA call)
- **Stripe** (test mode) — real charge-in, API-verified
- **Hermes** — orchestrates the loop; live dashboard streams every decision in real time

Built and run on local NVIDIA hardware as part of a live multi-machine Hermes fleet — not a localhost toy.

## Also built: Fleet FinOps mode (per-agent token billing)
Beyond governing one business's money, Agent CFO also governs the **agent workforce itself**. In fleet mode, every agent "employee" runs on Nemotron, its **real token usage is metered** (from NVIDIA's `usage.total_tokens`), converted to cost, billed to its department via a **real Stripe charge**, and **frozen if it blows its budget**. Verified live: Research and Sales agents metered + billed ($2.10, $2.12 on real token counts); an over-budget Support agent gets its spend capped. Same control layer, pointed at your AI headcount instead of your P&L — usage-based billing + hard budget caps for an autonomous workforce.

## Links
- Demo video: [attached]
- Live dashboard: streams the loop's P&L + audit feed in real time

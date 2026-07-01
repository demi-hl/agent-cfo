# Agent CFO

**The spend-governor for autonomous agents.**

Every company is being told to deploy AI agents. Almost none will let one touch their money. Agent CFO is the control layer that makes autonomous spend safe — an agent that earns, spends, and reinvests inside a policy it cannot exceed, with every dollar logged and anything over cap escalated to a human.

> It doesn't promise profit. It promises you'll never eat a loss you didn't authorize.

Built for the **Hermes Agent Accelerated Business Hackathon** (NVIDIA × Stripe × Nous Research).

## The loop (all real, no mocks)

1. **Reason** — the agent decides on **NVIDIA Nemotron** (`llama-3.3-nemotron-super-49b-v1`). Real margin math, not a template.
2. **Guard** — every action passes **NemoClaw** before money moves. Two gates: NVIDIA's live safety model (`nemotron-safety-guard-8b-v3`) screens *intent* (catches fraud); a local policy engine screens the *spend* (per-action cap, per-run cap, provider allow-list).
3. **Settle** — money moves on **Stripe**. A charge is created *and verified against Stripe's own API* before it's booked. The ledger never records money that didn't move.
4. **Reinvest** — surplus above a reserve floor is flagged reinvestable; below it, the agent holds.

## Two modes

- **Governance CFO** (`engine.py`) — governs a business's money: earns, refuses fraud, escalates over-cap spend, tracks net P&L.
- **Fleet FinOps** (`fleet_engine.py`) — governs the agent workforce: meters each agent's **real Nemotron token usage**, bills its department via Stripe, and freezes any agent that blows its budget.

## Run it

```bash
cp .env.example .env      # add your own Stripe test key + NVIDIA key
set -a && . ./.env && set +a
python3 engine.py         # governance loop
python3 fleet_engine.py   # fleet FinOps loop
```

The loop writes live state to `state/status.json`. The web app streams it.

### Dashboard

```bash
cd web && npm install && npm run dev   # http://localhost:3000
```

Landing page at `/`, live P&L + audit dashboard at `/dashboard`.

## Layout

| File | Role |
|---|---|
| `reasoning.py` | Routes decisions to NVIDIA Nemotron |
| `guard.py` | NemoClaw: safety-model intent gate + local spend policy |
| `stripe_ops.py` | Real Stripe charge-in, API-verified |
| `ledger.py` | P&L — only books money that actually moved |
| `engine.py` | Governance loop |
| `employees.py` / `fleet_engine.py` | Per-agent token metering + billing |
| `web/` | Next.js landing + live dashboard |

## Security

No secrets in this repo. Keys live only in a gitignored `.env` (see `.env.example`). Use **test-mode** Stripe keys only.

MIT.

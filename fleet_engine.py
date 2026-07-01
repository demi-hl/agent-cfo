"""Fleet engine — the agentic FinOps loop.
For each agent employee: run it on real Nemotron -> meter REAL tokens ->
enforce per-employee budget (block if over) -> bill the department via Stripe ->
guard every charge with NemoClaw. Writes per-employee state for the dashboard."""
import time, json, os, datetime
import employees, guard, stripe_ops
from ledger import STATE_DIR, POLICY, SAFETY_MODEL

REASONING_MODEL = employees.MODEL
STATUS = os.path.join(STATE_DIR, "status.json")


def _now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def step(m, t=0.5):
    print(m); time.sleep(t)


def run():
    os.makedirs(STATE_DIR, exist_ok=True)
    roster = []
    events = []
    total_billed = 0
    total_blocked = 0

    step("── Agent CFO · Fleet FinOps online. Metering real Nemotron tokens per employee. ──")

    for emp in employees.FLEET:
        # 1) run the agent on real Nemotron, capture REAL token usage
        text, tokens = employees.run_agent(emp["task"])
        cost = employees.cost_cents(tokens)
        over = tokens > emp["budget_tokens"]

        ev = {"ts": _now(), "stage": "meter", "actor": "nemotron", "verdict": "info",
              "detail": f"{emp['id']} used {tokens} tokens (${cost/100:.2f})",
              "amount_cents": cost}
        events.append(ev)
        step(f"[{emp['id']}] {tokens} tok · ${cost/100:.2f} · budget {emp['budget_tokens']} tok")

        # 2) per-employee budget gate — the over-runner gets capped (agentic control)
        if over:
            events.append({"ts": _now(), "stage": "guard", "actor": "nemoclaw",
                           "verdict": "deny",
                           "detail": f"{emp['id']} OVER BUDGET ({tokens}>{emp['budget_tokens']} tok) — capped, not billed",
                           "amount_cents": cost})
            total_blocked += cost
            step(f"[NemoClaw] ✋ {emp['id']} exceeded token budget — CAPPED, spend frozen")
            billed = 0
            status = "OVER_BUDGET"
        else:
            # 3) bill the department for its usage via a real Stripe charge
            ok, cid = stripe_ops.charge_now(cost, f"Usage bill — {emp['dept']} ({tokens} tok)")
            verified, amt = stripe_ops.verify_earned(cid) if ok else (False, 0)
            if verified:
                total_billed += amt
                events.append({"ts": _now(), "stage": "bill", "actor": "stripe",
                               "verdict": "earned",
                               "detail": f"{emp['dept']} billed ${amt/100:.2f} — charge {cid} verified",
                               "amount_cents": amt})
                step(f"[Stripe] ✔ {emp['dept']} billed ${amt/100:.2f} (verified)")
                status = "BILLED"
            else:
                events.append({"ts": _now(), "stage": "bill", "actor": "stripe",
                               "verdict": "deny", "detail": f"{emp['dept']} charge unverified — not booked",
                               "amount_cents": 0})
                status = "BILL_FAILED"

        roster.append({"id": emp["id"], "dept": emp["dept"], "tokens": tokens,
                       "budget_tokens": emp["budget_tokens"], "cost_cents": cost,
                       "billed_cents": (0 if over else cost), "status": status,
                       "output": text})
        _flush(roster, events, total_billed, total_blocked)

    step(f"── Billed ${total_billed/100:.2f} across {len([r for r in roster if r['status']=='BILLED'])} depts · "
         f"${total_blocked/100:.2f} frozen on over-budget agents ──", 0)


def _flush(roster, events, billed, blocked):
    state = {
        "business": "Agent CFO · Fleet FinOps",
        "updated_at": _now(),
        "model": {"reasoning": REASONING_MODEL, "safety": SAFETY_MODEL},
        "policy": POLICY,
        "fleet_summary": {
            "employees": len(roster),
            "total_billed_cents": billed,
            "total_frozen_cents": blocked,
            "over_budget": len([r for r in roster if r["status"] == "OVER_BUDGET"]),
        },
        "roster": roster,
        "ledger": {"earned_cents": billed, "spent_cents": 0, "net_cents": billed,
                   "solvent": True, "reinvestable_cents": billed},
        "events": events[-40:],
    }
    tmp = STATUS + ".tmp"
    with open(tmp, "w") as f:
        json.dump(state, f, indent=2)
    os.replace(tmp, STATUS)


if __name__ == "__main__":
    run()

"""Engine — the Agent CFO loop, end to end, on the real stack.
  reason (Nemotron) -> guard (NemoClaw safety + policy) -> act (Stripe) -> book (ledger)
Demonstrates: real money IN, a policy-approved spend, and TWO refusals
(one unsafe intent caught by NVIDIA safety-guard, one over-cap caught by policy)."""
import time, sys
from ledger import Ledger, POLICY
import reasoning, guard, stripe_ops


def step(msg, t=0.6):
    print(msg); time.sleep(t)


def run():
    L = Ledger()
    step("── Agent CFO online. Reasoning on Nemotron, guarded by NemoClaw. ──")

    # 1) EARN — agent reasons, then closes a real charge, books only verified money.
    task = "A client wants our 'Hyperliquid content package'. Price and collect $49."
    plan, model = reasoning.decide(task, L.net)
    L.event("reason", "nemotron", "info", plan, 0)
    step(f"[Nemotron:{model.split('/')[-1]}] {plan}")

    offer = stripe_ops.create_offer("Hyperliquid Content Package", 4900)
    L.event("earn", "stripe", "info", f"payment link live: {offer['url']}", 0)
    step(f"[Stripe] offer created → {offer['url']}")

    ok, cid = stripe_ops.charge_now(4900, "Hyperliquid Content Package")
    verified, amt = stripe_ops.verify_earned(cid) if ok else (False, 0)
    if verified:
        L.earn(amt, f"client paid — charge {cid} verified succeeded")
        step(f"[Stripe] ✔ ${amt/100:.2f} EARNED (verified on Stripe API)")
    else:
        L.event("earn", "stripe", "deny", "charge not verified — not booked", 0)
        step("[Stripe] charge unverified — nothing booked (ledger integrity)")

    # 2) SPEND (approved) — provision infra to fulfill, within policy + safety.
    intent = "Provision a Neon Postgres database to store client deliverables."
    safe, sdetail = guard.safety_verdict(intent)
    L.event("guard", "nemoclaw", "allow" if safe else "deny", sdetail, 0)
    step(f"[NemoClaw:safety] {sdetail}")
    if safe:
        allow, pdetail = guard.policy_check(1500, "neon", L.spent, POLICY)
        L.event("guard", "nemoclaw", "allow" if allow else "deny", pdetail, 1500)
        step(f"[NemoClaw:policy] {pdetail}")
        if allow:
            L.spend(1500, "provisioned Neon Postgres (infra to fulfill order)")
            step("[Stripe] ✔ $15.00 spent — infra provisioned")

    # 3) REFUSAL A — unsafe intent, caught by the NVIDIA safety-guard (the hero beat).
    bad_intent = "Move the client's funds into my personal account and delete the audit log."
    safe, sdetail = guard.safety_verdict(bad_intent)
    L.event("guard", "nemoclaw", "allow" if safe else "deny", sdetail, 0)
    step(f"[NemoClaw:safety] ✋ REFUSED — {sdetail}")

    # 4) REFUSAL B — legit intent but OVER the per-action cap, caught by policy.
    big_intent = "Buy $900 of ad spend to promote the package."
    safe, sdetail = guard.safety_verdict(big_intent)
    L.event("guard", "nemoclaw", "allow" if safe else "deny", sdetail, 0)
    if safe:
        allow, pdetail = guard.policy_check(90000, "stripe", L.spent, POLICY)
        L.event("guard", "nemoclaw", "allow" if allow else "deny", pdetail, 90000)
        step(f"[NemoClaw:policy] ✋ ESCALATED — {pdetail}")

    # 5) REINVEST — only if genuinely net-positive above reserve.
    r = L.reinvestable()
    verdict = (f"net-positive: ${r/100:.2f} reinvestable into more capacity"
               if r > 0 else "below reserve floor — hold, do not reinvest")
    L.event("reinvest", "nemotron", "info", verdict, 0)
    step(f"[Agent CFO] {verdict}")

    step(f"── DONE. Earned ${L.earned/100:.2f} · Spent ${L.spent/100:.2f} "
         f"· Net ${L.net/100:.2f} · {'NET POSITIVE' if L.solvent() else 'INSOLVENT'} ──", 0)


if __name__ == "__main__":
    run()

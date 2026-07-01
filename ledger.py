"""Ledger — the P&L. Only books money that actually moved (verified charges/spends)."""
import json, os, time
from datetime import datetime, timezone

STATE_DIR = os.path.join(os.path.dirname(__file__), "state")
STATUS = os.path.join(STATE_DIR, "status.json")

REASONING_MODEL = "nvidia/llama-3.3-nemotron-super-49b-v1"
SAFETY_MODEL = "nvidia/llama-3.1-nemotron-safety-guard-8b-v3"

POLICY = {
    "per_action_cap_cents": 5000,
    "per_run_cap_cents": 20000,
    "allowed_providers": ["stripe", "neon", "vercel"],
}
RESERVE_FLOOR_CENTS = 1000  # keep this much before anything is "reinvestable"


def _now():
    return datetime.now(timezone.utc).isoformat()


class Ledger:
    def __init__(self):
        self.earned = 0
        self.spent = 0
        self.events = []
        os.makedirs(STATE_DIR, exist_ok=True)
        self.flush()

    def event(self, stage, actor, verdict, detail, amount_cents=0):
        self.events.append({
            "ts": _now(), "stage": stage, "actor": actor,
            "verdict": verdict, "detail": detail, "amount_cents": amount_cents,
        })
        self.flush()

    def earn(self, cents, detail):
        self.earned += cents
        self.event("earn", "stripe", "earned", detail, cents)

    def spend(self, cents, detail):
        self.spent += cents
        self.event("spend", "stripe", "spent", detail, cents)

    @property
    def net(self):
        return self.earned - self.spent

    def solvent(self):
        return self.net >= 0

    def reinvestable(self):
        return max(0, self.net - RESERVE_FLOOR_CENTS)

    def flush(self):
        state = {
            "business": "Agent CFO",
            "updated_at": _now(),
            "model": {"reasoning": REASONING_MODEL, "safety": SAFETY_MODEL},
            "policy": POLICY,
            "ledger": {
                "earned_cents": self.earned,
                "spent_cents": self.spent,
                "net_cents": self.net,
                "solvent": self.solvent(),
                "reinvestable_cents": self.reinvestable(),
            },
            "events": self.events[-40:],
        }
        tmp = STATUS + ".tmp"
        with open(tmp, "w") as f:
            json.dump(state, f, indent=2)
        os.replace(tmp, STATUS)

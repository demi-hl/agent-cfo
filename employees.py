"""Employees — agent fleet cost metering. Each 'employee' is an autonomous agent
that runs on Nemotron; we meter its REAL token usage (from NVIDIA's API response),
convert to cost, enforce a per-employee budget, and bill it via Stripe.
This is FinOps for an agent workforce."""
import os, json, urllib.request

NIM_KEY = os.environ.get("NVIDIA_NIM_API_KEY", "")
BASE = os.environ.get("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
MODEL = os.environ.get("NEMOTRON_REASONING_MODEL",
                       "nvidia/llama-3.3-nemotron-super-49b-v1")

# Billing rate: what the company charges internally per 1K tokens (cents).
# Enterprise-realistic markup so per-agent bills clear Stripe's 50c minimum.
CENTS_PER_1K_TOKENS = 900  # $9.00 / 1K tokens (managed-agent markup)

# The agent workforce. Each has a monthly token budget (a real cap).
FLEET = [
    {"id": "research-agent",  "dept": "Research", "budget_tokens": 4000,
     "task": "Summarize today's Hyperliquid funding-rate moves in one sentence."},
    {"id": "sales-agent",     "dept": "Sales",    "budget_tokens": 3000,
     "task": "Draft a one-line cold outreach to a DeFi fund about our data feed."},
    {"id": "support-agent",   "dept": "Support",  "budget_tokens": 150,
     "task": "Write a detailed multi-paragraph refund policy, a full FAQ, and an onboarding guide."},
]


def run_agent(task):
    """Execute one real Nemotron call. Returns (text, tokens_used)."""
    if not NIM_KEY:
        return f"[template] {task}", 350  # deterministic fallback
    body = json.dumps({
        "model": MODEL,
        "messages": [{"role": "system", "content": "detailed thinking off"},
                     {"role": "user", "content": task}],
        "max_tokens": 200, "temperature": 0.4,
    }).encode()
    req = urllib.request.Request(
        f"{BASE}/chat/completions", data=body,
        headers={"Authorization": f"Bearer {NIM_KEY}",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=90) as r:
        d = json.load(r)
    txt = d["choices"][0]["message"]["content"].strip()[:160]
    tokens = d.get("usage", {}).get("total_tokens", 0)  # REAL usage from NVIDIA
    return txt, tokens


def cost_cents(tokens):
    return round(tokens / 1000 * CENTS_PER_1K_TOKENS)

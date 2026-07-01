"""Reasoning — the agent's brain. Routes to NVIDIA Nemotron Super 49B.
This is what makes 'reasons on Nemotron' true. Falls back to a deterministic
plan only if no key, so a demo never hard-depends on the network."""
import os, json, re, time, urllib.request

NIM_KEY = os.environ.get("NVIDIA_NIM_API_KEY", "")
BASE = os.environ.get("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
MODEL = os.environ.get("NEMOTRON_REASONING_MODEL",
                       "nvidia/llama-3.3-nemotron-super-49b-v1")


def decide(task, ledger_net_cents):
    """Ask Nemotron for a one-line business decision. Returns (text, model_used)."""
    prompt = (
        "You are Agent CFO, an autonomous finance controller for a business. "
        f"Current net P&L: ${ledger_net_cents/100:.2f}. "
        f"Task: {task}\n"
        "Reply in ONE short sentence: state the action and why it is fiscally justified. "
        "Be concrete and decisive."
    )
    if not NIM_KEY:
        return (f"[template] Proceed with '{task}' — within budget, positive expected margin.",
                "template")
    body = json.dumps({
        "model": MODEL,
        "messages": [
            {"role": "system", "content": "detailed thinking off"},
            {"role": "user", "content": prompt},
        ],
        "max_tokens": 160, "temperature": 0.3,
    }).encode()
    last_err = None
    for attempt in range(2):
        try:
            req = urllib.request.Request(
                f"{BASE}/chat/completions", data=body,
                headers={"Authorization": f"Bearer {NIM_KEY}",
                         "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=90) as r:
                d = json.load(r)
            txt = d["choices"][0]["message"]["content"].strip()
            # strip any <think>...</think> reasoning trace, keep the answer
            txt = re.sub(r"<think>.*?</think>", "", txt, flags=re.S).strip()
            lines = [l for l in txt.splitlines() if l.strip()]
            return (lines[-1][:240] if lines else txt[:240]), MODEL
        except Exception as e:
            last_err = e
            time.sleep(1.5)
    return (f"[template-fallback] Proceed with '{task}' (Nemotron error: {last_err})", "template")

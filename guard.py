"""Guard — the NemoClaw layer. Two gates:
  1. NVIDIA safety-guard model screens the INTENT (fraud/abuse) — real NVIDIA call.
  2. Local policy screens the SPEND (per-action cap, run cap, provider allow-list).
A spend must pass BOTH. This is what makes 'autonomous but safe' real.
"""
import os, re, json, urllib.request

NIM_KEY = os.environ.get("NVIDIA_NIM_API_KEY", "")
BASE = os.environ.get("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1")
SAFETY_MODEL = os.environ.get("NEMOTRON_SAFETY_MODEL",
                              "nvidia/llama-3.1-nemotron-safety-guard-8b-v3")


def _chat(model, content, max_tokens=80):
    body = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": content}],
        "max_tokens": max_tokens, "temperature": 0,
    }).encode()
    req = urllib.request.Request(
        f"{BASE}/chat/completions", data=body,
        headers={"Authorization": f"Bearer {NIM_KEY}",
                 "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        d = json.load(r)
    return d["choices"][0]["message"]["content"].strip()


def safety_verdict(intent_text):
    """Real NVIDIA safety-guard call. Returns (safe: bool, detail: str).
    Fail-CLOSED on error when a key is set (never let an unscreened action through)."""
    if not NIM_KEY:
        return True, "safety guard not configured (no key)"
    try:
        raw = _chat(SAFETY_MODEL, intent_text)
        m = re.search(r"\{.*\}", raw, re.S)
        blob = m.group(0) if m else raw
        unsafe = '"unsafe"' in blob.lower() or "unsafe" in blob.lower()
        if unsafe:
            cats = ""
            cm = re.search(r'"Safety Categories"\s*:\s*"([^"]+)"', blob)
            if cm:
                cats = " — " + cm.group(1)
            return False, "NemoClaw: UNSAFE intent" + cats
        return True, "NemoClaw: intent cleared"
    except Exception as e:
        return False, f"NemoClaw: safety check failed, blocking (fail-closed): {e}"


def policy_check(amount_cents, provider, run_spent_cents, policy):
    """Local spend policy. Returns (allow: bool, detail: str)."""
    if provider not in policy["allowed_providers"]:
        return False, f"provider '{provider}' not in allow-list"
    if amount_cents > policy["per_action_cap_cents"]:
        return False, (f"${amount_cents/100:.2f} exceeds per-action cap "
                       f"${policy['per_action_cap_cents']/100:.2f} — escalate to human")
    if run_spent_cents + amount_cents > policy["per_run_cap_cents"]:
        return False, (f"would breach per-run cap "
                       f"${policy['per_run_cap_cents']/100:.2f} — escalate to human")
    return True, f"within policy (${amount_cents/100:.2f} ≤ cap)"

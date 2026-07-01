"""Stripe — real money-in. Creates product/price/payment-link, drives a real
test charge (pm_card_visa auto-succeeds), and confirms it from Stripe's own API.
Only a VERIFIED succeeded charge is returned as earned — never book unmoved money."""
import os, json, urllib.request, urllib.parse

KEY = os.environ.get("STRIPE_API_KEY", "")
API = "https://api.stripe.com/v1"


def _post(path, data):
    body = urllib.parse.urlencode(data, doseq=True).encode()
    req = urllib.request.Request(f"{API}/{path}", data=body)
    req.add_header("Authorization", "Basic " + _basic())
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def _get(path):
    req = urllib.request.Request(f"{API}/{path}")
    req.add_header("Authorization", "Basic " + _basic())
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def _basic():
    import base64
    return base64.b64encode(f"{KEY}:".encode()).decode()


def create_offer(name, amount_cents):
    """Product + price + payment link = a real money-in surface. Returns link url."""
    prod = _post("products", {"name": name})
    price = _post("prices", {"product": prod["id"], "unit_amount": amount_cents,
                             "currency": "usd"})
    link = _post("payment_links", {"line_items[0][price]": price["id"],
                                   "line_items[0][quantity]": 1})
    return {"product": prod["id"], "price": price["id"],
            "link_id": link["id"], "url": link["url"]}


def charge_now(amount_cents, desc):
    """Drive a real test PaymentIntent that auto-succeeds. Returns (ok, charge_id)."""
    pi = _post("payment_intents", {
        "amount": amount_cents, "currency": "usd",
        "payment_method": "pm_card_visa", "confirm": "true",
        "description": desc,
        "automatic_payment_methods[enabled]": "true",
        "automatic_payment_methods[allow_redirects]": "never",
    })
    return pi.get("status") == "succeeded", pi.get("latest_charge") or pi.get("id")


def verify_earned(charge_id):
    """Confirm from Stripe's API the charge really succeeded+paid. Ground truth."""
    try:
        ch = _get(f"charges/{charge_id}")
        return bool(ch.get("paid") and ch.get("status") == "succeeded"), ch.get("amount", 0)
    except Exception:
        return False, 0

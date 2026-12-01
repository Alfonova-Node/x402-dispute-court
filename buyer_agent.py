#!/usr/bin/env python3
"""
buyer_agent.py — the BUYER side of the demo.

Walks the full Internet Court flow against the court contract:

  1. discovers the x402 paywall (402 + terms)
  2. registers the deal on the X402DisputeCourt (evidence anchor)
  3. pays via x402 (X-PAYMENT header) and receives the deliverable
  4. anchors the deliverable on-chain
  5. if the deliverable violates the terms -> open_dispute() -> judge()
     -> the GenLayer AI-validator jury returns RELEASE or REFUND

Usage:
  python3 buyer_agent.py <court_address> [--dispute]
"""
import json
import subprocess
import sys
import urllib.request
import urllib.error

SELLER = "http://127.0.0.1:4020"
RESOURCE = SELLER + "/summarize"
TERMS = ("A concise structured summary of the provided text: at most 5 bullet "
         "points, each a faithful compression of the source, no invented facts.")
AMOUNT = "0.05"


def genlayer(*args):
    """Shim for the genlayer CLI (read/write calls)."""
    out = subprocess.run(["genlayer", *args], capture_output=True, text=True)
    return out.stdout + out.stderr


def pay_x402(text: str) -> dict:
    """Discover 402 -> pay -> deliverable."""
    url = RESOURCE + "?text=" + urllib.parse.quote(text)
    try:
        urllib.request.urlopen(url, timeout=10)
        raise RuntimeError("expected 402")
    except urllib.error.HTTPError as e:
        if e.code != 402:
            raise
        terms = json.loads(e.read().decode())["x402"]
    print(f"  [x402] paywall discovered: {terms['amount']} {terms['asset']} -> {terms['payee']}")
    payment = json.dumps({
        "scheme": terms["scheme"],
        "network": terms["network"],
        "asset": terms["asset"],
        "amount": terms["amount"],
        "payee": terms["payee"],
        "from": "0x8adf8b79fd7d957d1750a33657f1702e38445bab",
    })
    req = urllib.request.Request(url, headers={"X-PAYMENT": payment})
    return json.loads(urllib.request.urlopen(req, timeout=10).read().decode())


def main():
    court = sys.argv[1]
    dispute = "--dispute" in sys.argv
    text = ("GenLayer is an AI-first blockchain where validators run large "
            "language models to reach consensus on subjective questions. "
            "Its Testnet Clarke is the mainnet release candidate and adds the "
            "economic layer: 1543 validator seats, pre-mainnet staking, and "
            "foundation delegation for community validators.")

    print("1) discover x402 paywall + pay")
    resp = pay_x402(text)
    deliverable = resp["deliverable"]
    print("  deliverable:", deliverable.splitlines()[0])

    print("2) anchor deal on the court")
    genlayer("write", court, "open_deal",
             "--args", "0x8adf8b79fd7d957d1750a33657f1702e38445bab",
             RESOURCE, AMOUNT, f'"{TERMS}"')

    print("3) anchor deliverable")
    genlayer("write", court, "mark_delivered", "--args", "0", f'"{deliverable}"')

    if dispute:
        print("4) deliverable violates terms -> open dispute")
        genlayer("write", court, "open_dispute", "--args", "0",
                 '"summary is generic truncation, not a faithful summary"')
        print("5) GenLayer jury judges...")
        out = genlayer("write", court, "judge", "--args", "0")
        print(out)
    else:
        print("4) happy path — no dispute, deal stands")

    print(genlayer("call", court, "get_deal", "--args", "0"))


if __name__ == "__main__":
    main()

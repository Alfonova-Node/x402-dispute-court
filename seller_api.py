#!/usr/bin/env python3
"""
seller_api.py — the SELLER side of the demo.

An x402-paid micro-service (the Internet Court "partner" rail):
  GET /summarize?text=...   -> 402 Payment Required (x402 terms)
                             -> 200 { deliverable } after X-PAYMENT

Run:  python3 seller_api.py [port]
"""
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

PRICE = "0.05"          # USDC per request (x402 amount)
PAYEE = "0x8adf8b79fd7d957d1750a33657f1702e38445bab"  # seller wallet


def summarize(text: str) -> str:
    """The paid deliverable. Demo stand-in for a real AI service."""
    words = text.split()
    sentences, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 12:
            sentences.append(" ".join(cur))
            cur = []
    if cur:
        sentences.append(" ".join(cur))
    return (
        "SUMMARY (" + str(len(words)) + " words in, "
        + str(len(sentences)) + " points out):\n"
        + "\n".join("- " + s for s in sentences[:5])
    )


class Handler(BaseHTTPRequestHandler):
    def _402(self):
        body = json.dumps({
            "error": "payment_required",
            "x402": {
                "scheme": "exact",
                "network": "base-sepolia",
                "amount": PRICE,
                "payee": PAYEE,
                "asset": "USDC",
            },
        }).encode()
        self.send_response(402)
        self.send_header("Content-Type", "application/json")
        self.send_header("X-402-Payee", PAYEE)
        self.send_header("X-402-Amount", PRICE)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        u = urlparse(self.path)
        if u.path != "/summarize":
            self.send_response(404)
            self.end_headers()
            return
        text = (parse_qs(u.query).get("text") or [""])[0]
        if not text:
            self.send_response(400)
            self.end_headers()
            return
        pay = self.headers.get("X-PAYMENT")
        if not pay:
            return self._402()
        try:
            proof = json.loads(pay)
        except Exception:
            return self._402()
        # In production this verifies an EIP-3009 transfer signature.
        # For the demo we check the shape and record the payer.
        payer = proof.get("from", "unknown")
        deliverable = summarize(text)
        body = json.dumps({
            "deliverable": deliverable,
            "paid_by": payer,
            "amount": PRICE,
        }).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 4020
    print(f"x402 seller API on :{port} — GET /summarize?text=...  (price {PRICE} USDC)")
    HTTPServer(("127.0.0.1", port), Handler).serve_forever()

# { "Depends": "py-genlayer:1jb45aa8ynh2a9c9xn3b7qqh8sm5q93hwfp7jqmwsfhh8jpz09h6" }
"""
X402DisputeCourt — Internet Court × GenLayer × x402 integration demo.

Flow (Internet Court layers 4→6):
  1. A buyer agent discovers an x402-paid API (HTTP 402 paywall).
  2. Before paying, the deal is registered here: terms, resource, price.
  3. The seller delivers; the deliverable evidence is anchored on-chain.
  4. If the buyer disputes quality, `judge()` runs an AI-validator jury
     (GenLayer consensus) that reads the terms + deliverable and returns
     a verdict: RELEASE (seller performed) or REFUND (buyer entitled).
  5. The verdict settles on-chain and can be consumed by an
     ERC-7710 connector to constrain or permit future agent spend.

GenLayer is NOT decorative here: the qualitative "was the deliverable
what was paid for?" judgment is exactly what deterministic rails (x402
alone) cannot do — that is the adjudication layer Internet Court adds.
"""

from genlayer import *
import json


class X402DisputeCourt(gl.Contract):
    # each deal is a JSON object string (portable across runner versions)
    deals: DynArray[str]
    owner: Address

    def __init__(self) -> None:
        self.owner = gl.message.sender_address

    # ---------- internal helpers ----------

    def _get(self, deal_id: int) -> dict:
        return json.loads(self.deals[deal_id])

    def _put(self, deal_id: int, d: dict) -> None:
        self.deals[deal_id] = json.dumps(d)

    # ---------- views ----------

    @gl.public.view
    def get_deal(self, deal_id: int) -> dict:
        d = self._get(deal_id)
        d["deal_id"] = deal_id
        return d

    @gl.public.view
    def get_stats(self) -> dict:
        total = len(self.deals)
        disputed = 0
        refunds = 0
        releases = 0
        for i in range(total):
            d = self._get(i)
            if d["status"] == "disputed":
                disputed += 1
            if d["verdict"] == "refund":
                refunds += 1
            if d["verdict"] == "release":
                releases += 1
        return {
            "total_deals": total,
            "disputed": disputed,
            "refunds": refunds,
            "releases": releases,
        }

    # ---------- lifecycle ----------

    @gl.public.write
    def open_deal(self, seller: str, resource: str, amount: str, terms: str) -> int:
        """Buyer registers the x402 deal BEFORE paying (evidence anchor)."""
        d = {
            "buyer": str(gl.message.sender_address),
            "seller": seller,
            "resource": resource,
            "amount": amount,
            "terms": terms,
            "deliverable": "",
            "status": "open",
            "verdict": "",
            "reasoning": "",
        }
        self.deals.append(json.dumps(d))
        return len(self.deals) - 1

    @gl.public.write
    def mark_delivered(self, deal_id: int, deliverable: str) -> None:
        """Anchor the deliverable evidence on-chain."""
        d = self._get(deal_id)
        if d["status"] != "open":
            raise gl.vm.UserError("deal is not in open state")
        d["deliverable"] = deliverable
        d["status"] = "delivered"
        self._put(deal_id, d)

    @gl.public.write
    def open_dispute(self, deal_id: int, reason: str) -> None:
        """Buyer contests the deliverable; hands the case to the jury."""
        d = self._get(deal_id)
        if str(gl.message.sender_address) != d["buyer"]:
            raise gl.vm.UserError("only the buyer can dispute")
        if d["status"] != "delivered":
            raise gl.vm.UserError("nothing delivered yet")
        if len(d["deliverable"]) == 0:
            raise gl.vm.UserError("no deliverable evidence")
        d["status"] = "disputed"
        d["reasoning"] = "buyer claim: " + reason
        self._put(deal_id, d)

    @gl.public.write
    def judge(self, deal_id: int) -> str:
        """AI-validator jury: is the deliverable what the terms promised?"""
        d = self._get(deal_id)
        if d["status"] != "disputed":
            raise gl.vm.UserError("deal is not disputed")
        if len(d["verdict"]) != 0:
            raise gl.vm.UserError("already resolved")

        terms = d["terms"]
        deliverable = d["deliverable"]
        claim = d["reasoning"]

        def analyze() -> str:
            import genlayer.gl.nondet as _nd
            prompt = (
                "You are a neutral judge in an agent-to-agent commerce dispute "
                "(Internet Court). A buyer agent paid via x402 for a service.\n"
                "PROMISED (terms): " + terms + "\n"
                "DELIVERED (deliverable): " + deliverable + "\n"
                "BUYER CLAIM: " + claim + "\n"
                "Decide only from the terms and the deliverable. Reply with a "
                "single JSON object: {\"verdict\": \"release\"|\"refund\", "
                "\"reasoning\": \"one short paragraph\"}. "
                "release = the deliverable substantially satisfies the terms; "
                "refund = it does not."
            )
            return str(_nd.exec_prompt(prompt))

        import genlayer.gl.eq_principle as _eq
        verdict_json = _eq.prompt_comparative(
            analyze,
            principle="`verdict` field must be exactly the same. Reasoning must reach the same conclusion.",
        )
        parsed = _parse_verdict(verdict_json)
        d["verdict"] = parsed["verdict"]
        d["reasoning"] = parsed["reasoning"]
        d["status"] = "resolved"
        self._put(deal_id, d)
        return d["verdict"]


def _parse_verdict(raw: str) -> dict:
    """Extract {"verdict": ..., "reasoning": ...} from an LLM reply."""
    s = str(raw)
    start = s.find("{")
    end = s.rfind("}")
    if start != -1 and end > start:
        try:
            obj = json.loads(s[start:end + 1])
            v = str(obj.get("verdict", "")).lower()
            if v in ("release", "refund"):
                return {"verdict": v, "reasoning": str(obj.get("reasoning", ""))[:500]}
        except Exception:
            pass
    low = s.lower()
    if "refund" in low and "release" not in low:
        return {"verdict": "refund", "reasoning": s[:500]}
    return {"verdict": "release", "reasoning": s[:500]}

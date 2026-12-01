# x402 Dispute Court — GenLayer × Internet Court (Mission 101)

An **Internet Court Partner Demo** integrating [x402](https://www.x402.org) (the agent-commerce payment rail) with **GenLayer Intelligent Contracts** as the *adjudication layer*.

Part of the [Internet Court](https://internetcourt.org) consortium vision (GenLayer-led, 28 partners): agentic commerce needs more than deterministic payment rails — when a buyer agent disputes the *quality* of a deliverable, deterministic contracts cannot judge "was this what was paid for?". GenLayer's AI-validator jury can.

## Architecture (Internet Court layers 4→6)

```
┌─────────────────────────────────────────────────────────┐
│  Layer 6: ADJUDICATION — X402DisputeCourt (GenLayer)     │
│    AI-validator jury reads terms + deliverable,          │
│    returns RELEASE or REFUND via eq_principle consensus  │
├─────────────────────────────────────────────────────────┤
│  Layer 5: EVIDENCE ANCHOR — deals anchored on-chain      │
│    open_deal() BEFORE payment; deliverable anchored      │
│    after delivery; dispute hands case to the jury        │
├─────────────────────────────────────────────────────────┤
│  Layer 4: PAYMENT — x402 (HTTP 402 paywall)              │
│    seller API returns 402 + X-PAYMENT-REQUIRED terms;    │
│    buyer agent pays via X-PAYMENT header                 │
└─────────────────────────────────────────────────────────┘
```

## Components

- `contracts/x402_dispute_court.py` — GenLayer Intelligent Contract (deployed on StudioNet):
  - `open_deal(seller, resource, amount, terms)` — buyer anchors the promised terms before paying
  - `mark_delivered(deal_id, deliverable)` — seller's deliverable is anchored as evidence
  - `open_dispute(deal_id, reason)` — buyer contests quality
  - `judge(deal_id)` — **AI-validator jury**: `gl.nondet.exec_prompt` + `gl.eq_principle.prompt_comparative` → verdict `release`/`refund` settles on-chain
  - `get_deal`, `get_stats` — views
- `seller_api.py` — x402 seller (HTTP 402 paywall → X-PAYMENT → 200 deliverable)
- `buyer_agent.py` — buyer agent: discovers paywall, registers deal on-chain, pays x402, anchors deliverable, disputes, calls judge

## Demo run (StudioNet, contract `0x3644E211a4Cba88CAc075Eda75F7577631afD8a7`)

1. Buyer hits the seller API → `402` + terms `{scheme, network, asset: USDC, amount: 0.05, payee}`
2. Buyer registers the deal on-chain with the promised terms
3. Buyer pays via `X-PAYMENT` → receives deliverable → deliverable anchored on-chain
4. Buyer disputes: *"summary is generic truncation, not a faithful summary as promised"*
5. `judge()` runs the AI-validator jury. Actual on-chain verdict:

```
status:   resolved
verdict:  refund
reasoning: "The deliverable says 39 words in, and the output is also about
39 words... it is the source text cut into four line-wrapped chunks, not a
compression. The bullets break mid-sentence... It does not deliver the
'faithful compression' the terms promised."
```

The jury read the terms and the deliverable and ruled **refund** — a qualitative judgment deterministic rails (x402 alone) cannot make. That is the adjudication layer Internet Court adds.

## Why GenLayer is not decorative here

x402 settles *whether payment happened*. It cannot settle *whether the deliverable was what was paid for*. The GenLayer consensus runs LLM validators that read the anchored terms + deliverable and reach consensus on the subjective question — exactly the layer the Internet Court consortium designates as adjudication.

## Usage

```bash
genlayer network set studionet
genlayer deploy --contract contracts/x402_dispute_court.py
python3 seller_api.py &            # :4020
genlayer write <addr> open_deal --args '"eip155:1:<seller>"' '"http://127.0.0.1:4020/summarize"' '"0.05 USDC"' '"A concise structured summary: at most 5 bullet points, each a faithful compression of the source, no invented facts."'
genlayer write <addr> judge --args 0
```

*Built for GenLayer Season 2, Mission 101 — Internet Court Partner Demo.*

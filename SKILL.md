---
name: internet-court-x402-dispute
description: Run the x402 Dispute Court demo — pay an x402 API, anchor the deal on GenLayer, dispute quality, and get an AI-validator jury verdict.
---

# x402 Dispute Court (GenLayer × Internet Court)

Adjudication layer for agent-to-agent commerce: x402 settles payment,
GenLayer's AI-validator jury settles *quality* disputes.

## Prerequisites

```bash
npm install -g genlayer
genlayer network set studionet        # gasless; testnet-clarke also works
genlayer account import --name glcourt --private-key <key>
genlayer account use glcourt
```

## Deploy the court

```bash
genlayer deploy --contract contracts/x402_dispute_court.py
# note the Contract Address from the receipt
```

## Run the seller (x402 paywall)

```bash
python3 seller_api.py        # serves :4020, returns 402 + X-PAYMENT-REQUIRED
```

## Full flow

```bash
COURT=<deployed address>
BUYER=eip155:1:<buyer addr>          # CAIP-10 form; a bare 0x… is parsed as an
                                     # Address by the CLI and mismatches str params

# 1. anchor the promised terms BEFORE paying
genlayer write $COURT open_deal --args "\"$BUYER\"" \
  '"http://127.0.0.1:4020/summarize"' '"0.05 USDC"' \
  '"A concise structured summary: at most 5 bullet points, each a faithful compression of the source, no invented facts."'

# 2. pay the paywall (buyer_agent.py does 402 -> X-PAYMENT -> 200)
python3 buyer_agent.py

# 3. anchor the deliverable as evidence
genlayer write $COURT mark_delivered --args 0 '"<deliverable text>"'

# 4. dispute quality
genlayer write $COURT open_dispute --args 0 '"not what the terms promised"'

# 5. AI-validator jury (takes ~2 min: exec_prompt + eq_principle consensus)
genlayer write $COURT judge --args 0

# 6. read the verdict
genlayer call $COURT get_deal --args 0
genlayer call $COURT get_stats
```

## Gotchas (learned the hard way on StudioNet)

- `gl.Struct` does not exist in this runner — store records as `DynArray[str]` + JSON.
- `self.deals.length` does not exist — use `len(self.deals)`.
- `gl.message.sender_account` does not exist — use `gl.message.sender_address`.
- `gl.exec_prompt` does not exist — import `genlayer.gl.nondet` and call
  `nondet.exec_prompt`; equivalence is `genlayer.gl.eq_principle.prompt_comparative`.
- CLI args that look like `0x<40 hex>` are auto-parsed as Address and will fail
  a `str` parameter — prefix with a CAIP-10 chain (`eip155:1:0x…`).
- Write calls are async: `judge()` submits and settles in ~2 minutes; poll
  `get_deal` until `status == "resolved"`.

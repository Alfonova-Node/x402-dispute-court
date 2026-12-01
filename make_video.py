"""Render 45s demo video for Mission 101 (x402 Dispute Court)."""
from PIL import Image, ImageDraw, ImageFont
import subprocess, os

W, H = 1280, 720
FPS = 10
DUR = 45
OUT = "/root/ic-demo/demo.mp4"
FR = "/root/.hermes/cache/scratch/frames"
os.makedirs(FR, exist_ok=True)

BG = (13, 17, 30)
FG = (230, 237, 243)
ACC = (88, 166, 255)
GRN = (63, 220, 130)
RED = (255, 107, 107)
DIM = (110, 125, 145)

def font(sz, bold=False):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

F_T = font(44, True); F_H = font(34, True); F_B = font(26); F_S = font(21); F_M = font(30, True)

def base(title, step=None, total=6):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 86], fill=(20, 27, 45))
    d.text((40, 24), "x402 Dispute Court — GenLayer x Internet Court", font=F_H, fill=FG)
    d.text((40, 108), title, font=F_T, fill=ACC)
    if step:
        for i in range(total):
            x = 40 + i * 200
            c = GRN if i < step else (DIM if i == step else (40, 50, 70))
            d.rectangle([x, 660, x + 180, 676], fill=c)
        labels = ["402 paywall", "open_deal", "x402 pay", "anchor", "dispute", "AI judge"]
        for i, lb in enumerate(labels):
            x = 40 + i * 200
            d.text((x, 682), lb, font=font(16), fill=GRN if i < step else DIM)
    return img

def mono(img, lines, x=40, y=190, c=FG, fnt=None):
    d = ImageDraw.Draw(img)
    yy = y
    for ln in lines:
        d.text((x, yy), ln, font=fnt or F_B, fill=c)
        yy += 34 if fnt is None or fnt == F_B else 30
    return img

def wrap(s, n=68):
    out = []
    for para in s.split("\n"):
        cur = ""
        for w in para.split(" "):
            if len(cur) + len(w) + 1 > n:
                out.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        out.append(cur)
    return out

SCENES = []
# S1 title
img = base("Agent-to-agent commerce needs a court.", 0)
mono(img, [
    "Buyer agents pay sellers via x402 (HTTP 402 paywall).",
    "",
    "But what if the deliverable is bad?",
    "Deterministic rails settle PAYMENT - not QUALITY.",
    "",
    "GenLayer adds the adjudication layer: an AI-validator",
    "jury that reads the terms + the deliverable and rules.",
], c=FG)
SCENES += [img] * 45
# S2 402
img = base("1. Buyer discovers the x402 paywall", 1)
mono(img, [
    "$ curl 'http://127.0.0.1:4020/summarize?text=GenLayer is...'",
    "",
    "HTTP/1.1 402 PAYMENT REQUIRED",
    "X-PAYMENT-REQUIRED: {",
    '    "scheme": "exact",  "network": "base",',
    '    "asset": "USDC",    "amount": "0.05",',
    '    "payee": "0x8adf8b79fd7d957d1750a33657f1702e38445bab"',
    "}",
], c=GRN)
SCENES += [img] * 45
# S3 open_deal
img = base("2. Deal anchored on-chain BEFORE paying", 2)
mono(img, [
    "genlayer write $COURT open_deal --args \\",
    '  "eip155:1:0x8adf...5bab"  \\',
    '  "http://127.0.0.1:4020/summarize" \\',
    '  "0.05 USDC" \\',
    '  "A concise structured summary: at most 5 bullet points,"',
    '   "each a faithful compression, no invented facts."',
    "",
    "-> Write operation successfully executed",
], c=GRN)
SCENES += [img] * 45
# S4 pay
img = base("3. Buyer pays via X-PAYMENT", 3)
mono(img, [
    "X-PAYMENT: {scheme: exact, network: base,",
    "  asset: USDC, amount: 0.05, payee: 0x8adf...5bab}",
    "",
    "HTTP/1.1 200 OK",
    "",
    "SUMMARY (39 words in, 4 points out):",
    "- GenLayer is an AI-first blockchain where validators run",
    "  large language models to",
    "- reach consensus on subjective questions. Testnet Clarke is",
    "  the mainnet release candidate",
    "  ...",
], c=GRN)
SCENES += [img] * 45
# S5 anchor
img = base("4. Deliverable anchored as evidence", 4)
mono(img, [
    "genlayer write $COURT mark_delivered --args 0 \\",
    '  "SUMMARY (39 words in, 4 points out): ..."',
    "",
    "-> Write operation successfully executed",
    "",
    "The deliverable is now on-chain evidence,",
    "immutable and timestamped.",
], c=GRN)
SCENES += [img] * 45
# S6 dispute
img = base("5. Buyer disputes the quality", 5)
mono(img, [
    "genlayer write $COURT open_dispute --args 0 \\",
    '  "summary is generic truncation, not a faithful',
    '   summary as promised"',
    "",
    "-> Write operation successfully executed",
    "",
    "Status: disputed. The case goes to the jury.",
], c=GRN)
SCENES += [img] * 45
# S7 judge
img = base("6. judge(): AI-validator jury (GenLayer consensus)", 6)
mono(img, [
    "genlayer write $COURT judge --args 0",
    "",
    "gl.nondet.exec_prompt(prompt)  -> each validator's LLM reads",
    "  TERMS + DELIVERABLE + CLAIM",
    "gl.eq_principle.prompt_comparative(analyze,",
    '  principle="verdict must be exactly the same")',
    "",
    "tx 0x80ab76139bad579a01520103e9ff6e22c3c176b718a4bee8daf8b666f3f6025a",
], c=GRN)
SCENES += [img] * 45
# S8 verdict
img = base("VERDICT: refund", 6)
mono(img, [
    "status:   resolved",
    "verdict:  refund",
    "",
    'reasoning: "The deliverable says 39 words in, and the output is',
    "also about 39 words... it is the source text cut into four",
    "line-wrapped chunks, not a compression. The bullets break",
    "mid-sentence... It does not deliver the 'faithful compression'",
    'the terms promised."',
], c=RED)
SCENES += [img] * 45
# S9 why
img = base("Why GenLayer is not decorative", 6)
mono(img, [
    "x402 settles WHETHER payment happened.",
    "It cannot settle WHETHER the deliverable was what was paid for.",
    "",
    "GenLayer consensus runs LLM validators that read the anchored",
    "evidence and reach consensus on the subjective question -",
    "exactly the adjudication layer Internet Court adds.",
    "",
    "get_stats -> {total_deals: 1, disputed: 0, refunds: 1}",
], c=ACC)
SCENES += [img] * 45
# S10 outro
img = base("Mission 101 - Internet Court Partner Demo", 6)
mono(img, [
    "github.com/Alfonova-Node/x402-dispute-court",
    "",
    "Contract (StudioNet):",
    "0x3644E211a4Cba88CAc075Eda75F7577631afD8a7",
    "",
    "x402 (payment) + GenLayer (adjudication)",
    "= the Internet Court stack for agentic commerce.",
], c=GRN)
SCENES += [img] * 45

n = 0
for s in SCENES:
    s.save(f"{FR}/f{n:04d}.png")
    n += 1
print("frames:", n)
subprocess.run(["/root/.hermes/tools/ffmpeg-9.0.1-linux-x64/bin/ffmpeg", "-y", "-framerate", str(FPS),
                "-i", f"{FR}/f%04d.png", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-crf", "23", OUT], capture_output=True)
print("video:", os.path.getsize(OUT), "bytes")

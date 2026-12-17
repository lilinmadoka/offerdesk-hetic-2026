# Offerdesk

**A supplier can ship on Friday. Your customer needs the goods on Friday morning. Would you accept the order?**

> **AI Agents for Founders Challenge — HETIC 2026**
>
> - **Live Interactive Demo (Zero Install):** [lilinmadoka.github.io/offerdesk-hetic-2026/](https://lilinmadoka.github.io/offerdesk-hetic-2026/)
> - **25-Order Blind Evaluation Audit:** [Offerdesk-blind.html](https://lilinmadoka.github.io/offerdesk-hetic-2026/Offerdesk-blind.html)
> - **Human Time-Saved Report (`n = 4`):** [reports/Offerdesk-time-report.md](reports/Offerdesk-time-report.md)
> - **Walkthrough Video (02:50 · 1080p):** [Watch on YouTube](https://youtu.be/nIGUx_C4W6w) · [MP4](reports/Offerdesk-demo.mp4) · [transcript](reports/Offerdesk-demo.md)
> - **Devpost Submission Write-Up:** [reports/Offerdesk-Devpost.md](reports/Offerdesk-Devpost.md)

![Offerdesk order verification workflow](docs/Offerdesk-architecture.png)

## Who Uses Offerdesk

Offerdesk is built for the founder of a **1 to 3 person physical-goods studio or small wholesale distributor** (for example, a small brand selling ceramic tableware, canvas bags, or candles to local retail shops, cafés, and pop-up markets) operating without an ERP system or a dedicated purchasing team.

When a B2B retail buyer emails an urgent wholesale order, the founder has to reconcile three scattered sources before replying:
1. **Warehouse shelf stock:** free units after subtracting stock reserved for standing accounts.
2. **Upstream wholesale quotes (1 to 3 vendors):** active vs. withdrawn quotes, whole-carton vs. single-unit pricing, minimum/maximum lots, one-time flat freight fees, and **arrival** vs. **dispatch** guarantees.
3. **Cash cap and target gross margin:** maximum upfront cash before buyer payment and minimum acceptable order margin.

Offerdesk pairs **one optional free-tier model extraction call** (with line-level source citations) with a **deterministic local integer-cent solver** and explicit **human-in-the-loop verification**. It never sends emails or places purchase orders automatically.

## Key Evaluation Results

### 1. Frozen Blind 3-Arm Evaluation (25 complex orders, Groq Free `qwen/qwen3.8-27b`)

| Arm | Exact Complete Plans | Correct 3-Way Decisions | Wrong Approvals |
|---|---:|---:|---:|
| Direct LLM Prompt (Arm A) | 2 / 25 | 4 / 25 | 2 |
| 2-Turn General Tool Agent (Arm B) | 0 / 25 | 14 / 25 | 5 |
| **Offerdesk Hybrid Agent (Arm C, Frozen)** | **24 / 25** | **25 / 25** | **0** |

- Inspect every scored case live: [Offerdesk-blind.html](https://lilinmadoka.github.io/offerdesk-hetic-2026/Offerdesk-blind.html)
- Independent solver check: verified against an independent dynamic program across **3,000 simulated orders** (0 discrepancies).

### 2. Consented Human Time-Saved Pilot (`n = 4`, balanced sequences A–D)

| Condition | Strictly Correct | Wrong Approvals | Mean Paired Time (4 matched pairs, 3 participants) |
|---|---:|---:|---:|
| Manual review (order file + calculator) | 4 / 8 | 2 | 125.8 s |
| **Offerdesk-assisted review** | **8 / 8** | **0** | **32.3 s (74.3% relative time saved)** |

- Full verbatim report & caveats: [reports/Offerdesk-time-report.md](reports/Offerdesk-time-report.md)
- Study protocol: [reports/Time-Saved-Protocol.md](reports/Time-Saved-Protocol.md)

## Quick Start

### Option A: Zero-Install Browser Demo (Fastest)
Open the hosted interactive demo directly in any browser:
**[https://lilinmadoka.github.io/offerdesk-hetic-2026/](https://lilinmadoka.github.io/offerdesk-hetic-2026/)**

It runs 100% client-side with zero network calls and includes:
1. **Before vs. After** comparison across 3 real wholesale order traps.
2. **Try the Agent** 3-step interactive walkthrough across 5 canonical scenarios (late dispatch, conflicting stock counts, withdrawn quote, carton surplus reuse, split-supplier dependency).
3. **Own Order** standalone local calculator with gross-margin floor, reusable surplus credit, and `.txt` decision-note export.

### Option B: Run the Full Local Python App
Requires **Python 3.10+** (standard library only, zero `pip install`):

```sh
cd app
python3 app.py
```

Then open [http://127.0.0.1:8765/](http://127.0.0.1:8765/) (or `#pitch` for the River Market pricing example and `#scenarios` for conflicting warehouse reports). Saved offline replays work without any API key; live extraction optionally uses Groq's free API tier (`GROQ_API_KEY`).

## Repository Structure

```text
.
├── README.md
├── app/                     # Verified local Python 3.10+ application (zero external dependencies)
├── docs/                    # GitHub Pages live site (Interactive Demo + Blind Evaluation Report)
└── reports/                 # Devpost write-up, Time-Saved report & protocol, demo video, audit archives
```

## AI Disclosure

- Runtime extraction uses `qwen/qwen3.8-27b` on Groq's free API tier (1 optional call per live order, reasoning off, 512-token cap, zero paid fallback). Offline replays and manual entry make zero network calls.
- Coding assistants (OpenAI Codex and Factory Droid) helped with implementation, synthetic evaluation cases, browser verification, and documentation. Deterministic Python and browser JavaScript perform all financial calculations. The walkthrough video (`reports/Offerdesk-demo.mp4`) uses Microsoft Azure Neural TTS (`en-US-AndrewNeural`) narration.

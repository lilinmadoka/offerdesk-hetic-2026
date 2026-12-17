# Offerdesk

**A supplier can ship on Friday. Your customer needs the goods on Friday morning. Would you accept the order?**

## The founder problem

Offerdesk is built for founders of **1 to 3 person physical-goods studios and small wholesale distributors** (tableware, canvas totes, candles, specialty packaged goods selling to local shops, cafés, and pop-ups) operating without an ERP or purchasing team.

When a retail buyer emails an urgent wholesale order, the founder must reconcile three scattered sources before replying:
1. **Warehouse shelf stock:** how many units are actually free after subtracting stock reserved for standing accounts.
2. **Upstream supplier quotes (1 to 3 vendors):** active vs. withdrawn quotes, whole-carton vs. single-unit pricing, minimum/maximum lots, one-time flat freight fees, and whether each supplier guarantees **arrival** (not just dispatch) before the buyer's deadline.
3. **Cash cap and margin floor:** maximum upfront cash you can front before the buyer pays, and whether the selling price clears your target gross margin.

Miss one reserved count, withdrawn quote, or shipping-versus-arrival clause, and a small studio either **accepts an unfulfillable or money-losing order** or **turns away a profitable order** that a two-supplier split could have covered inside budget.

## Walkthrough example

In the interactive demo, *River Market* opens Friday morning and urgently requests **84 ceramic cups** at **$3.40/cup**. Your warehouse holds 34 cups with 8 reserved, leaving **26 free** and a **58-cup gap** to buy inside a **$171 cash cap**.

- **Trap caught before math runs:** *Sage Wholesale* looks cheapest at $21/carton, but only promises Friday *dispatch* rather than Friday-morning *arrival*. Offerdesk excludes it automatically.
- **Exact local math:** Buying 4 cartons from *Orchard Ceramics* (48 cups) + 10 singles from *Flint Goods* costs **$168.00** including one-time freight fees ($3.00 inside cap).
- **Zero-token counteroffer:** Cash fits, but $3.40/cup yields **22.97% gross margin** (below the 25% goal). Testing **$3.50/cup** locally (zero extra AI calls) raises margin to **25.17%** and profit to **$74.00** on the exact same purchase split.
- **Conflicting records & partial delivery:** In a second scenario where two warehouse sheets disagree (12 vs. 28 free totes), Offerdesk refuses to guess, blocks approval, computes the exact **break-even stock (25 free totes)**, and calculates the largest safe partial delivery (**19 totes for $28** inside the $30 cap) if the lower count holds.

## Architecture and frugality

![Offerdesk order verification architecture](https://lilinmadoka.github.io/offerdesk-hetic-2026/Offerdesk-architecture.png)

Offerdesk separates **language parsing** from **financial math**:
- **1 optional free-tier model call** (`qwen/qwen3.8-27b` on Groq Free, reasoning disabled, 512-token cap) extracts structured terms plus clickable source-line citations.
- **Zero-dependency Python 3.10+ standard library** (and client-side JavaScript in the offline showcase) runs deterministic guardrails for supported amendments, delivery windows, pack limits, and an exact integer-cent enumerator across up to 3 suppliers.
- **Zero-token scenario testing:** founders compare up to 8 pricing, stock, budget, or partial-delivery scenarios locally without making another model call. Saved replays and manual entry make **zero API calls**.

## Human Judgment

- **What the agent does:** Parses messy emails, stock CSVs, and supplier quotes into cited structured terms; automatically flags withdrawn offers, dispatch-vs.-arrival mismatches, and conflicting stock counts; computes exact cent-level vendor splits, break-even stock, and margin projections.
- **What the human decides:** Verifies clickable source citations; resolves ambiguous or conflicting warehouse reports; sets cash limits, margin targets, and reusable carton surplus assumptions; tests counteroffers or smaller deliveries; unlocks the explicit verification checkpoint; and communicates externally with buyers or suppliers.
- **Why this boundary matters:** A wrong wholesale commitment puts a founder's upfront cash and customer reputation at immediate risk. Editing any term automatically clears prior confirmation so the founder never approves stale numbers. Unresolved conflicts keep approval locked, and **Offerdesk never auto-sends emails or places purchase orders**.

## Time-Saved Report

**Before Offerdesk (Manual workflow):** Cross-checking a buyer email, warehouse CSV (deducting reserved stock), and 3 supplier quote sheets with carton multiples, MOQs, one-time freight fees, and delivery clauses using a calculator under deadline pressure.

**After Offerdesk (Assisted workflow):** Reviewing a pre-extracted cited draft with automatic trap flags, instant cent-level optimal purchase split, and a human verification checkpoint.

### Consented Human Pilot (`n = 4`, balanced A–D sequences)

On December 16–17 we ran a consented 4-participant first-time human pilot using counterbalanced sequences A, B, C, and D (1 participant per sequence, 0 incomplete, 0 automated or familiar sessions excluded). Participants completed the offline Chinese-language trial packet containing identical numeric terms, traps, and exact scoring keys to `Offerdesk-trial.html`, scored verbatim with `Offerdesk-organizer.html`:

| Condition | Strictly Correct | Skipped | Incorrect Referrals to Review | Mean Paired Time (4 matched correct pairs, 3 participants) |
|---|---:|---:|---:|---:|
| Manual review (order file + calculator) | 4 / 8 | 0 | 2 | 125.8 s |
| **Offerdesk-assisted review** | **8 / 8** | **0** | **0** | **32.3 s (93.5 s saved · 74.3% faster)** |

- Under manual review, two participants missed a withdrawn supplier quote and wrongly approved an over-budget order. With Offerdesk, all 8 assisted tasks were strictly correct with **0 wrong approvals**.
- **Caveats:** Timing excludes file collection and model API wait; tasks are fictional and paired by difficulty; restricting paired timing to correctly completed pairs in a small `n = 4` pilot limits statistical generalization.
- Read the full verbatim report and protocol: [Offerdesk-time-report.md](https://lilinmadoka.github.io/offerdesk-hetic-2026/Offerdesk-time-report.md) · [Time-Saved-Protocol.md](https://github.com/lilinmadoka/offerdesk-hetic-2026/blob/main/reports/Time-Saved-Protocol.md).

## Agent Reliability & Blind Benchmark

On December 15 we ran a frozen 3-arm blind evaluation on **25 of 60 planned synthetic orders** before hitting Groq's free daily request limit, all using the exact same free model (`qwen/qwen3.8-27b`):

| Arm | Exact Complete Plans | Correct 3-Way Decisions | Wrong Approvals |
|---|---:|---:|---:|
| Arm A — Direct LLM Prompt | 2 / 25 | 4 / 25 | 2 |
| Arm B — 2-Turn General Tool Agent | 0 / 25 | 14 / 25 | 5 |
| **Arm C — Frozen Offerdesk Hybrid Agent** | **24 / 25** | **25 / 25** | **0** |

- Arm A suffered 18 JSON validation failures. Arm B scored 0/25 strictly (6/25 if relaxing the gap-field definition) because self-orchestrated tool calls frequently mis-passed constraints or interpreted gap as post-purchase shortage.
- In an exploratory baseline feeding the same Offerdesk extraction to a generic optimizer with basic field conversion, it matched 21/25 plans and 25/25 decisions; Offerdesk fixed 3 plans where a delivery window extended two hours past the buyer deadline (all from one template).
- In an independent solver verification on **3,000 simulated orders** with clean inputs, an independent dynamic program confirmed exact minimum spend or insufficient supply on all 3,000/3,000 cases (a greedy sequential rule missed 21 of 1,290 feasible orders).
- Inspect all 25 scored cases live: [Offerdesk-blind.html](https://lilinmadoka.github.io/offerdesk-hetic-2026/Offerdesk-blind.html).

## Try Offerdesk at No Cost

- **Live zero-install browser demo (fastest for judges):** [https://lilinmadoka.github.io/offerdesk-hetic-2026/](https://lilinmadoka.github.io/offerdesk-hetic-2026/) — 100% client-side, zero network calls, featuring a 10-second Before vs. After comparison, 5 interactive 3-step wholesale order scenarios, and a standalone own-order calculator.
- **Public GitHub repository & audit archives:** [https://github.com/lilinmadoka/offerdesk-hetic-2026](https://github.com/lilinmadoka/offerdesk-hetic-2026)
- **Full local Python app (zero `pip install`):** Clone the repository, ensure Python 3.10+, and run:
  ```sh
  cd app
  python3 app.py
  ```
  Open `http://127.0.0.1:8765/#pitch` (ceramic cups pricing) or `http://127.0.0.1:8765/#scenarios` (conflicting stock counts). Built-in offline replays require no account or API key; live extraction optionally uses a free Groq API key (`GROQ_API_KEY`).

## AI Disclosure Statement

| Model / Tool | Provider | Role | Plan / Cost | Calls & Token Estimate per Run |
|---|---|---|---|---|
| `qwen/qwen3.8-27b` | Groq API | Optional live extraction of order terms & source-line citations | **Free tier** (no paid fallback, no auto-retry) | **1 call / live order** (reasoning off, 512-token completion cap; ~1,237 mean total tokens across 123 earlier primary generations). **0 calls** in offline replays, scenario tests & manual entry. |
| Deterministic Solver & Guardrails | Local Python 3.10+ stdlib & browser JS | Exact integer-cent optimization, clause checks, margin & break-even math | **Local / Open** ($0) | 0 tokens / 0 API calls |
| `Gemini 3.5 Flash-Lite` *(dev experiment only)* | Google Free API | Exploratory comparison during early prototyping; **not** used in runtime or the 3-arm benchmark | Free tier (unused at runtime) | 0 calls at runtime |
| OpenAI Codex & Factory Droid *(build-time only)* | OpenAI / Factory | Assisted with design, coding, synthetic cases, testing, analysis, and writing | Build-time only (not in runtime) | 0 calls at runtime |
| Playwright, Azure Neural TTS (`en-US-AndrewNeural`), FFmpeg *(demo media only)* | Local / Microsoft | Captured 1080p screens and synthesized walkthrough narration for the demo video | Demo production only | 0 calls at runtime |

## Responsible AI

- **Data used:** All demos, the 25-order blind evaluation, the 3,000-order solver check, and the 4-participant human pilot use **100% synthetic fictional wholesale orders** (*River Market*, *Harbor Bakery*, etc.). No real customer emails, third-party PII, or proprietary pricing records were collected or published.
- **Privacy & security:** The hosted showcase and offline replays make zero external network requests. In live Groq mode, Offerdesk displays an input preview so founders can remove sensitive details before sending one bounded request. No API keys, credentials, or raw participant files are committed to the repository or video. Exported decision notes remain strictly local.
- **Known limitations:** Scope is currently **single-SKU orders in USD** across **up to 3 suppliers**. Profit estimates exclude taxes, overhead, and unlisted fees. Multi-item bundles, foreign exchange, informal phone amendments, and ambiguous delivery windows still require manual verification.
- **Bias & failure cases:**
  - *Documented runtime failure (Order 15 of the frozen 25-order blind evaluation):* Frozen Offerdesk missed two units released from quarantine. The order still exceeded budget (so the 3-way Hold decision remained correct), but the suggested vendor allocation was wrong. Version v30 displays both source lines and the explicit inventory arithmetic for this case while preserving the original frozen benchmark hashes untouched.
  - *LLM failure mode addressed:* General prompting and multi-turn tool calling can sound fluent while silently hallucinating carton multiples or approving over-budget orders (2 wrong approvals in Arm A, 5 in Arm B). Offerdesk mitigates this by restricting the LLM strictly to cited extraction and delegating all arithmetic and approval gates to deterministic code + human sign-off.
  - *Evaluation caveats:* The blind audit stopped at 25/60 orders due to Groq's free daily quota, and the human pilot is a small `n = 4` study on fictional paired tasks. Results demonstrate concrete reliability gains on these order traps rather than universal performance across all B2B procurement workflows.

## Team

- **Jiaxing Yan (`@lilinmadoka`) — Lead / Core Developer:** System architecture, bounded AI extraction harness, deterministic integer-cent solver, 25-order blind evaluation, interactive browser demo, and walkthrough video.
- **`@yjx-wjj` — Co-contributor:** Testing support, human Time-Saved pilot coordination, and submission QA.

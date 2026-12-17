# Offerdesk

**A supplier can ship on Friday. Your customer needs the goods on Friday morning. Would you accept the order?**

## Who uses Offerdesk (the real-world business scenario)

Offerdesk is built for the founder of a **1 to 3 person physical-goods studio or small wholesale distributor** (for example, a small brand selling ceramic tableware, canvas bags, or candles to local retail shops, cafés, and pop-up markets) operating without an ERP system or a dedicated purchasing team.

When a B2B retail buyer emails an urgent wholesale order, the founder has to check three scattered places before replying:
1. **Your warehouse shelf**: how many units are actually free after subtracting stock already reserved for other customers.
2. **Upstream wholesale suppliers (1 to 3 vendors)**: who still has an active quote, whether they sell by whole cartons or singles, what minimum lots and one-time freight fees apply, and whether they guarantee **arrival** (not just dispatch) before the buyer's deadline.
3. **Your own cash cap and target margin**: how much cash you can afford to front to suppliers before the buyer pays, and whether the selling price leaves enough order profit.

Miss one reserved count, withdrawn quote, or shipping-versus-arrival distinction, and a small founder either **accepts an unfulfillable or money-losing order** (risking cash loss or a broken customer promise) or **turns away a profitable order** that a two-supplier split could have covered inside budget.

## What the founder sees

In the demo, you run a small tableware studio. A local retail customer (*River Market*, opening Friday morning) emails an urgent order for **84 ceramic cups**. Your warehouse holds 34 cups, but eight are reserved for another customer, leaving 26 free and a 58-cup shortfall to buy from upstream suppliers. Your upfront cash limit is $171. The cheapest supplier (*Sage*) only promises dispatch on Friday, so you exclude it. Buying four cartons from *Orchard* and ten singles from *Flint* costs $168 including one-time freight fees, fitting inside the $171 cap.

The founder still has a reason to hesitate. At $3.40 per cup the estimated margin is 22.97%, below the 25% target. Trying $3.50 raises the estimated margin to 25.17% without changing the purchase plan. The founder saves a note asking for buyer agreement and delivery confirmation.

## Human judgment

A reviewer checks source references, quantities, delivery promises, cash and pricing assumptions. Unresolved fields can block a plan. Changing a term clears the prior confirmation. Only a verified, feasible result permits discussion of fulfillment. A founder can always choose to hold or ask for clarification. Offerdesk sends no messages and places no orders.

When two warehouse reports disagree, the founder can test both stock counts, change the budget or propose a smaller delivery. Comparing outcomes leaves the original order intact. Any quantity or price change requires agreement outside the app.

## Architecture and cost

![Order workflow](Offerdesk-architecture.png)

One optional model request extracts terms and source lines. Local Python code checks supported amendments, fees and pack limits. It compares whole-pack combinations for up to three suppliers, using integer cents. A founder can compare up to eight scenarios without another inference request. Scope is one product and USD. Verify missing offers, delivery windows and revisions manually. Profit estimates exclude overhead, taxes and unspecified costs.

## What we tested

On December 15 we completed 25 of 60 planned synthetic orders before reaching the Groq free daily request limit. Frozen Offerdesk matched 24 complete plans and all 25 three-way decisions. A two-turn general tool workflow matched 14 decisions. Its strict score was zero, partly because the model often interpreted the gap as the remaining shortage after purchase. Removing the gap requirement brought its score to 6/25. The direct-answer arm had 18 JSON validation failures. Prompt design and output handling affect these results.

For a closer comparison we also supplied the same model extraction to a generic optimizer with basic field conversion. This exploratory baseline matched 21 plans and all 25 decisions. Offerdesk corrected three plans that relied on a delivery window extending two hours beyond the buyer deadline. All three came from one template. This small study does not establish a general performance advantage.

On order 15, Offerdesk missed two units released from quarantine. The order still exceeded the budget, but the suggested allocation was wrong. The updated product shows the two source lines and the inventory arithmetic for this case. The original evaluation remains unchanged. [Inspect all 25 cases](Offerdesk-blind.html).

In a separate solver test with correct structured inputs, an independent dynamic program confirmed minimum spend or insufficient supply on all 3,000 simulated orders. A sequential purchasing rule missed 21 of the 1,290 orders that fit the cash limit. On a different set of 105 resolved document replays the two algorithms made the same budget decisions. The benefit depends on the order mix.

### Human Time-Saved pilot (n = 4, balanced A–D)

On December 16–17 we ran a consented 4-participant human pilot using counterbalanced sequences A, B, C, and D (1 participant per sequence, 0 incomplete, 0 automated or familiar sessions excluded). Participants completed the offline Chinese-language trial packet containing identical numeric terms, traps, and exact scoring keys to `Offerdesk-trial.html`, and results were scored verbatim with `Offerdesk-organizer.html`:

- **Manual review (order file + calculator):** `4 / 8` strictly correct, `0` skipped, **`2` incorrect referrals to review** (two participants missed a withdrawn supplier quote and approved an over-budget order).
- **Offerdesk-assisted review (saved Qwen draft + local solver + human verification):** **`8 / 8` strictly correct**, `0` skipped, **`0` incorrect referrals to review**.
- **Paired timing (strictly restricted to matched pairs correct under both conditions — 4 pairs from 3 participants):** mean manual time **`125.8 s`** vs. mean assisted time **`32.3 s`** (mean difference **`93.5 s`**, **`74.3%` relative time saved**).

Timing excludes file collection and model wait, tasks are fictional and paired by difficulty, and selecting only correctly completed pairs in a small `n = 4` sample limits generalization. [Read the Time-Saved Report](Offerdesk-time-report.md).

## Try the demo for free

- **Live interactive browser demo (fastest for judges):** Visit [https://lilinmadoka.github.io/offerdesk-hetic-2026/](https://lilinmadoka.github.io/offerdesk-hetic-2026/) (or open `Offerdesk-Interactive-Demo.html` offline in any browser) — zero install, zero network calls, featuring a 10-second Before vs. After comparison, 5 interactive 3-step wholesale order scenarios, and a standalone own-order calculator.
- **Public GitHub repository & audit artifacts:** [https://github.com/lilinmadoka/offerdesk-hetic-2026](https://github.com/lilinmadoka/offerdesk-hetic-2026) (live blind evaluation audit: [Offerdesk-blind.html](https://lilinmadoka.github.io/offerdesk-hetic-2026/Offerdesk-blind.html)).
- **Full local Python app:** Clone the repo (or extract `Offerdesk-v30.zip`), use Python 3.10 or newer, and run `python3 app.py` in `app/` (or `Offerdesk/`). Visit [the pricing example](http://127.0.0.1:8765/#pitch) and [the inventory example](http://127.0.0.1:8765/#scenarios). Saved model output makes the walkthrough available without registration, credentials, or API credits.

## AI disclosure

- Runtime extraction uses Qwen3.8 27B on Groq's free API tier. One live order uses one request with reasoning disabled and a 512-token completion cap. The 123 successful primary generations in a previous mixed evaluation averaged about 1,237 reported total tokens. Input length varies. There is no automatic retry or paid fallback. Saved replays and manual entry make zero model calls.
- Earlier development experiments also tested Google's Gemini 3.5 Flash-Lite via its free API. It is not required for the application. The current three-arm comparison uses only Groq. The general tool arm gets two model turns.
- Coding assistants (OpenAI Codex and Factory Droid) assisted with design, implementation, synthetic orders, testing, analysis and writing. Python and browser JavaScript perform all financial calculations deterministically. Playwright drove the demo capture and browser tests. The English walkthrough uses captured 1080p product screens, Microsoft Azure Neural TTS (`en-US-AndrewNeural`) narration, and FFmpeg. The demo illustrates a decision workflow and does not represent a timed human session.

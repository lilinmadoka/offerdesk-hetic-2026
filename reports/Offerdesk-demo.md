# Offerdesk | English demo script (02:50 · 1080p)

Fictional wholesale orders. Product screens captured at 1920×1080 from the offline v30 browser showcase (`Offerdesk-Interactive-Demo.html`), the local Python server (`app.py`), and the frozen 25-order blind evaluation report (`Offerdesk-blind.html`). Narration synthesized with Microsoft Azure Neural TTS (`en-US-AndrewNeural`) and assembled with FFmpeg. No customer approval, order, or message is sent.

## Business context (who is who)

- **The user**: Founder of a 1 to 3 person physical-goods studio or small wholesale distributor operating without an ERP or purchasing team.
- **The customer**: *River Market*, a local retail shop opening Friday morning that needs 84 ceramic cups in time for launch.
- **The upstream suppliers**: *Orchard Ceramics* (cartons of 12), *Flint Goods* (singles), and *Sage Wholesale* (cheapest per carton, but only promises Friday dispatch rather than Friday-morning arrival).
- **The founder's dilemma**: After subtracting reserved stock, you must front cash (up to a $171 cash cap) to buy the remaining cups from suppliers and decide whether the deal is feasible and profitable before replying to the buyer.

## 00:00  The founder's dilemma

A supplier ships Friday. Your customer opens Friday morning. Would you accept the order? Small product studios handle urgent B2B orders without an ERP, juggling reserved stock, cartons, freight, and cash caps.

## 00:14  One order, three traps

River Market needs eighty-four ceramic cups before Friday opening at three dollars forty each. The warehouse has thirty-four cups with eight reserved, a hundred-seventy-one-dollar cap, and three supplier quotes.

## 00:26  Cited AI extraction

One bounded free-tier model call extracts structured terms with clickable citations. Clicking shelf stock spotlights the exact warehouse line: twenty-six free cups, leaving fifty-eight to buy.

## 00:37  Catching the late quote

Before any math runs, guardrails catch hidden clauses. Sage Wholesale looks cheapest at twenty-one dollars a carton, but only promises Friday dispatch, not morning arrival. Offerdesk excludes it automatically.

## 00:50  Cash fits. Margin doesn't.

Our local integer-cent solver finds the cheapest valid split: four Orchard cartons plus ten Flint singles for a hundred sixty-eight dollars including freight. Cash fits, but margin is twenty-two point nine seven percent, below our twenty-five percent goal.

## 01:05  Zero-token counteroffer

One click tests three dollars fifty per cup with no second AI call. Margin climbs to twenty-five point one seven percent and profit hits seventy-four dollars on the exact same purchase split.

## 01:16  Founder makes the call

Offerdesk never sends messages or places orders automatically. Approval stays locked until the founder verifies the numbers, picks a decision, and exports a clean note for the buyer and warehouse.

## 01:28  Refusing to guess

When two warehouse sheets disagree, twelve free totes versus twenty-eight, Offerdesk blocks approval instead of guessing, compares both outcomes, and solves the exact break-even count: confirm at least twenty-five free totes.

## 01:41  Safe partial delivery

If only twelve totes are on the shelf, one click computes the largest affordable partial delivery: nineteen totes for twenty-eight dollars, keeping spend inside the thirty-dollar cap.

## 01:51  Price any custom order

Founders can also price any custom order completely offline. Enter stock, cash cap, and up to three quotes, and Offerdesk flags loss-making orders, credits reusable carton surplus, and exports a summary.

## 02:04  Zero-dependency engine

Behind the browser showcase runs a complete local Python app using only the standard library: zero paid services, built-in offline replays, and one optional free Groq extraction for live orders.

## 02:16  24/25 vs 2/25 & 0/25

In a frozen blind benchmark of twenty-five complex orders on the same free Qwen model, direct prompting solved two, a general tool agent solved zero with five wrong approvals, and Offerdesk solved twenty-four complete plans, all twenty-five decisions, and zero wrong approvals.

## 02:33  74.3% faster. Zero errors.

In our four-participant human pilot, manual review scored four of eight with two wrong approvals. With Offerdesk, participants hit eight of eight, zero wrong approvals, and saved seventy-four point three percent of review time. Try Offerdesk live in your browser.

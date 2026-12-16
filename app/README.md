# Offerdesk

**Built for 1–3 person physical-goods studios and small wholesale distributors** (for example, founders selling ceramic tableware, bags, candles, or packaged goods to local retail shops, cafés, and pop-up markets without an ERP system or dedicated purchasing team).

When a B2B retail buyer emails an urgent wholesale order, you have to reconcile warehouse inventory (subtracting units already reserved for other customers) with scattered upstream supplier quotes (different carton sizes, minimum lots, flat freight fees, withdrawals, and shipping-versus-arrival promises) before deciding whether you can afford to front the restock cash and commit to the buyer. Offerdesk helps you inspect the evidence, verify the math locally, and make that call for one product and one order at a time.

[Pricing walkthrough](docs/DEMO.md) · [Margin comparison](docs/margin.png) · [Multi-file review](docs/files.png) · [Timed review](docs/study.png) · [Withdrawn quote](docs/withdrawn.png)

## Run locally

Use Python 3.10 or later. Extract the folder, open a terminal there and run the following command. Only the Python standard library is required.

```sh
python3 app.py
```

On Windows use `py -3 app.py`. Open [the local review page](http://127.0.0.1:8765/). Stop with Ctrl+C. For a different port add `--port 8766` and open the URL it prints. The server only listens on this computer.

**Offline replay** starts with a saved Qwen3.8 27B draft. The 19 extraction replays and all other examples are fictional. The first eight use earlier model outputs. The next eleven use the current prompt, including three repeat orders. River Market adds illustrative founder inputs to a saved Qwen file extraction. The separate reusable-stock exercise is hand-entered. Errors are preserved. The app loads no answer key. Select **+ Manual order** for your own local calculations. Enter the source text and distinct supplier names, then fill in each term yourself. Neither of these modes sends data to a model.

## Compare conflicting reports

Open [Conflicting counts](http://127.0.0.1:8765/#scenarios) or see the [scenario comparison](docs/scenarios.png). The warehouse reports 12 and 28 free bags for an order of 32. At $4 per bag, one report implies $80 in purchases and the other $16. The $30 budget covers seven bags. Ask the warehouse to confirm at least 25 free bags. Check the L2 and L3 references before entering a confirmed value under **Check the inputs**.

Open **Compare scenarios** on any ordinary order. Select buyer units, free stock or the cash cap and enter two distinct values for each selected field. With three variables you get eight combinations. Other terms follow the current order. Check profitability to see each split's estimated profit and margin. All comparisons use the local planner. They never fill the actual order, confirm inputs or authorize a purchase. The downloaded review note includes the scenarios and any detected candidate sources.

For unresolved fields the page looks for common English and Chinese quantity, free-stock and budget phrases. Two distinct matches start a comparison. Check references and edit the assumptions if necessary. These text matches can miss alternative wording or pick up old numbers. With more than two candidates, choose your own pair. For a single cash-only comparison that changes the decision, the app checks the exact quantity or stock boundary between the two values when their difference is at most 10,000 units. With a budget comparison it reports the minimum required cap. Timed tasks do not show scenarios.

### Negotiate a smaller quantity

In [Conflicting counts](http://127.0.0.1:8765/#scenarios), enter 12 as a trial free-stock figure under **Check the inputs**. The order needs $80 against a $30 cap. The maximum affordable quantity is 19 units, using the 12 in stock and buying seven units for $28. Select **Compare 19 vs 32 units** to see both order sizes under both inventory assumptions. This replaces the two buyer-quantity scenario values. The original 32-unit order stays on hold. The buyer must approve any change.

This option appears on a cash-only hold if a positive smaller order fits. It accounts for minimum lots and one fixed fee per supplier. Check profitability separately. If the buyer requires full delivery, do not assume they will accept a change.

### Check released inventory

When one on-hand count includes quarantined units, no stock is reserved, and a later QA statement explicitly releases part of that same count, the draft can show both lines and the calculation. Check the batch, timestamp and released quantity before relying on it. Multiple revisions, conditional releases and other inventory formats require manual review.

### Review partial drafts

The local draft reader can pair a sender line such as “From: Cedar” with an immediately following withdrawal such as “Please disregard our quote.” in the same imported text document. Both lines remain visible. This requires the original file map. Edited previews and pasted text lose that map. Unclear attribution leaves the vendor for manual review. Confirm the terms or explicitly exclude the offer. Other valid quotes stay available. Invalid fields are listed together.

If the model omitted a maximum, a statement like “Cedar has 3 cases of 8” can supply a proposed limit of three when the extracted pack size is eight. A local-reading label identifies this suggestion. Check it against the quote. Complex conditions, unknown wording and missing suppliers still need review. Malformed or truncated model responses can still prevent a draft.

Where the evidence is explicit, the local reader checks a signed order amendment against its original quantity, multiplies identical buyer groups, and normalizes purchase quantities in pieces to whole packs. The review shows the arithmetic. Related vendor lines can include earlier terms. Verify which version is current. A matching unconditional freight waiver may remove a shipping charge. Delivery checks include some explicit, same-day, 24-hour delivery windows with a single deadline. Verify dates, time zones and guarantees manually. Unrecognized wording can still lead to incorrect or incomplete drafts.

## Check the price before replying

Try [River Market pricing](http://127.0.0.1:8765/#pitch). The saved model draft supplies buyer quantity, stock, spending limit and quotes. The example founder adds a $3.40 selling price, $2 stock cost and 25% target. The cheapest on-time purchase fits the $171 cap but misses that target. Select **Try $3.50 per unit**. Notice that the cash outlay stays the same as order profit changes. Confirm the new price with the buyer before making any commitment.

For a different order, select **Check profitability** and supply your own inputs. These fields are local and editable. If stock will be consumed, enter its actual unit cost. Without a known cost, return to cash-only mode and leave margin unresolved. The original timed exercise remains cash-only.

[Reusable stock](http://127.0.0.1:8765/#margin) shows why a higher cash outlay might be useful. Turn on **I can reuse the surplus** to compare the least cash that reaches your target with the highest estimated profit and fewest extras within budget. If no split clears both limits, the first option displays the best in-budget profit for negotiation. If all splits are over budget it displays the least cash required. Only a selected plan that meets both checks can advance to discussion when profitability is enabled.

### What the estimate includes

- Sales revenue covers every ordered unit. Order cost includes the existing units used at their stated cost, all new goods and a fixed fee once per used vendor. Cash covers all new goods and those fees. Existing stock is already paid for.
- Surplus has zero value by default. With reuse checked, its value is the number of extra units times the average new goods cost per unit, rounded once to cents. All fees stay with this order. The downside shows profit if none of the extras are used. The reuse threshold assumes each reusable unit retains the same average cost.
- The solver considers splits where dropping a pack or removing a minimum lot would leave a shortage. It never deliberately buys removable units to dilute the average cost. Ties favor lower cash, then fewer extras and sorted pack counts.
- Estimated order margin divides profit by sales revenue. The target check uses exact cents and basis points. The minimum price is a positive per-unit quote rounded up to cents for the selected split. Changing price can change the preferred split. Confirm all terms before use.

## Try the three-file sample

Open [the sample](http://127.0.0.1:8765/#sample) or select **New order → Load sample files → Review saved sample**. To test file import, select all three files in `examples/files/demo` together. The server reads the buyer email, inventory CSV and supplier CSV on this computer. The saved draft is available for the sample text. Inspect the source of the excluded quote. Shipping on Friday cannot guarantee arrival by Friday morning. Check the minimum purchase and lower the cash cap to $167.99 to see the one-cent overrun. The downloaded note includes original source references.

## Import your own order

Select **New order** and choose up to eight files in one selection. Files are sorted by name, so number them in chronological order. Each file can be up to 128 KiB and the combined preview must fit in 4,000 characters. Import replaces the previous preview. Use one SKU and USD. Supply only the relevant rows and check all values before proceeding.

- TXT and MD use UTF-8. Plain-text EML uses the subject and text body. Attachments, sender headers and HTML-only messages are excluded. Put quotes in separate files.
- CSV and TSV use UTF-8 and a distinct header per column. Each row is labeled with its headings. A blank cell is shown as [blank]. For quoted rows spanning multiple lines, the row reference is the last physical line.
- Convert spreadsheet tabs to CSV first. PDF, image and native spreadsheet import are unavailable.
- The preview can contain signatures and quoted correspondence. Redact sensitive details. Edits remove the original file references. Your files are processed by the local server in memory. If you select **Extract with Qwen**, only the preview and extraction instructions go to Groq. Manual calculations stay local.

## Timed review

Open [Timed review](http://127.0.0.1:8765/#timed) in a fresh tab. Choose the assigned sequence A–D, indicate any prior exposure and start. Four different prepared orders alternate between independent calculation and assisted review according to the sequence. A manual calculation can use a separate calculator or spreadsheet. A saved draft needs no key. Live mode sends two fictional orders to Groq and includes model wait time. Check each proposal against its sources. Use Hold when the cheapest purchase is over budget and Discuss fulfillment when it fits. Enter zero packs for unused suppliers.

Download one final JSON record before closing the tab. It includes timings, answers, changes, tab visibility events and task status. It contains no participant name or original files. Keep the file local unless you choose to share it. Replay omits model latency and both methods start with prepared materials. The timer does not measure document collection or import. Automated and previously seen sessions are excluded from the primary comparison. The package omits study scoring keys.

## Three more things to try

1. **Withdrawn quote** opens first. Click North's L4 reference to check the withdrawal in the buyer file. A second quote lacks a carton size. Only Lark remains and is one candle short. A new quote or a confirmed extra unit could change the outcome. Do not restore an offer until you have checked its terms.
2. **Conflicting counts** leaves free stock blank. There are two reports from the same time. Compare 12 and 28 side by side. Buying 20 bags costs $80 against a $30 cap. With 28 in stock the cost falls to $16. These are scenarios only. Ask the warehouse to resolve the conflict before marking the input verified.
3. **Missing pack limit** shows a real model omission. B can supply only 11 single units. Check the source, enter 11 in B's maximum column and observe the one-unit shortfall. **Minimum order** and **Minimum order · revised** also show the same order before and after the extraction change.

Choose a decision. You can ask for clarification or hold an incomplete order. Discussion of fulfillment requires a feasible plan within budget and a human check. Download the text note if needed. Edits clear prior confirmation and the displayed note. No message, order or approval is sent. Notes may contain information you typed.

## Live extraction with your own Groq free-tier account

Confirm that your account has free access to the model and quota available. Stop the offline server first. Start the server with the following command and enter your key at the hidden prompt, or set GROQ_API_KEY in your environment. Keep keys out of files and command arguments.

```sh
python3 app.py --live
```

Select **New order**. Use fictional or redacted material. Provide a single USD order and one to three named suppliers. Put each source on a separate line. Include the buyer quantity, free stock, approved cash limit, units per pack, price per pack, flat fee, minimum and maximum packs, and guaranteed delivery where timing matters. Vendor names typed into the separate manual field are only used for manual entry.

**Extract with Qwen** sends the order text and extraction instructions to Groq in one generation request. Qwen3.8 27B runs without reasoning, in JSON mode, with a 512-token output cap. No automatic retry or fallback provider is used. The server follows system proxy settings. If access fails, keep the order text and switch to manual entry. Calculations and corrections remain local.

## How a decision is formed

Qwen proposes quantities, prices, exclusions and source lines. Click the line references to inspect the original evidence. Line numbers refer to non-empty lines. The local adapter checks basic structure, links vendor names to cited lines, converts dollars to integer cents and preserves missing values. A matching source line can still be misinterpreted. Verify supplier names, missing vendors, quantity, pack size, fees, timing and conflicting reports. For an entirely omitted vendor, use manual entry or clarify the source and extract again.

The solver uses free stock first, then compares whole-pack combinations under vendor limits. It minimizes new cash, then extra pieces, then pack counts in sorted vendor order. It charges a fixed fee once per used supplier. If removing a selected supplier makes the plan unaffordable or impossible, the review shows that risk. Changes rerun the solver without a model call.

The prototype can assume timely delivery when timing is not mentioned, a one-pack minimum and zero fees when omitted. Exclude unverified offers. The app does not model taxes, exchange rates, overhead, returns, substitute items, delivery routing or large orders. It estimates cash needs and leaves commercial commitments to the human reviewer. A draft can miss a supplier, quote change or constraint. Check against the source even when the proposed totals look correct.

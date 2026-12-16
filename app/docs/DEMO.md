# Offerdesk · A wholesale order in under three minutes

Start the local app with `python3 app.py`. Use [River Market pricing](http://127.0.0.1:8765/#pitch) and reset the example before recording. This script uses a saved Qwen3.8 27B extraction of fictional documents. Keep the replay label visible. The selling price, stock cost and target are sample founder assumptions.

| Time | On screen | Narration |
|---|---|---|
| 0:00–0:20 | Show the name, the order file and the highlighted request. | A shop wants 84 ceramic cups by Friday morning. Before I reply, I need to know whether we can deliver, what we have to pay now and what price would make the order worth taking. |
| 0:20–0:50 | Show the three source files. Select the stock reference and then Sage's line reference. | This is a saved extraction from Qwen. It read a customer email, an inventory table and supplier quotes. We have 34 cups on hand, but eight are reserved. Sage looks cheap. Check the delivery column. They only promise to dispatch on Friday. I leave that offer out. |
| 0:50–1:15 | Show the selected split. Uncheck Flint, observe the shortage, then restore it. | Our shortage is 58. The local solver compares whole packs and charges each supplier's fee once. Without Flint there isn't enough supply. Four cartons from Orchard and ten cups from Flint cost $168, just inside our $171 cash cap. |
| 1:15–1:45 | Show the founder inputs and the margin breakdown. | I entered our stock cost of two dollars per cup and our proposed selling price of three forty. The existing cups add $52 to order cost. At $220 in total costs, the estimated margin is only 22.97 percent. My target is 25 percent. |
| 1:45–2:10 | Click **Try $3.50 per unit**. Keep the cash and profit numbers in view. | The tool rounds the minimum quote up to the next cent. At three fifty a cup, order profit rises to $74 and the estimated margin reaches 25.17 percent. The cash outlay stays at $168. All of that recalculation happens locally. |
| 2:10–2:35 | Check the terms, choose **Ask for clarification**, enter “Confirm buyer accepts $3.50 and both suppliers can deliver.” Create and download the note. | The buyer still needs to accept the new price. I want both suppliers to confirm arrival. My note records the decision, assumptions and source locations. Offerdesk sends no messages and places no orders. |
| 2:35–2:50 | Show the replay label and the import page. | You can try the examples offline. For a new fictional order, live mode sends reviewed text to Groq once. Check the extracted terms against the originals. Profit here excludes taxes, overhead and costs that were never entered. |

The times are suggested recording cues. They are not user-study results. For a separate inventory-risk example, open [Reusable stock](http://127.0.0.1:8765/#margin).

## Optional inventory decision · 30 seconds

Open [Conflicting counts](http://127.0.0.1:8765/#scenarios). Show the two reports by clicking L2 and L3. Explain that the buyer needs 32 bags and only $30 is approved. The lower stock count means $80 in new purchases. The higher count means $16. The useful question for the warehouse is whether at least 25 bags are available. Show the empty stock field, the disabled verification step and the review note containing both scenarios. Every calculation is local.

## Optional quantity negotiation

On the inventory example, test a free stock figure of 12. The $30 cap buys seven more units. Select **Compare 19 vs 32 units**. Show the four possible outcomes. The proposed smaller order costs $28 in new spending under the lower stock assumption. The full order stays on hold. Explain that only the buyer can agree to a quantity change. Open the review note to show the evidence and assumptions.

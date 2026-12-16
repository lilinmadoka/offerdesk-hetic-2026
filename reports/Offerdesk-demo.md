# Offerdesk | English demo script

Fictional wholesale orders. Product screens captured from the offline v28 replay. The narration is synthetic. No customer approval, order or message is sent.

## Business context (who is who)

- **The user**: Founder of a 1 to 3 person physical-goods studio / small wholesale distributor operating without an ERP or purchasing team.
- **The customer**: *River Market*, a local retail shop opening Friday morning that needs 84 ceramic cups in time for launch.
- **The upstream suppliers**: *Orchard* (cartons of 12), *Flint* (singles), and *Sage* (cheapest per pack, but only promises Friday dispatch rather than Friday-morning arrival).
- **The founder's dilemma**: After deducting reserved inventory, you must front cash (up to a $171 cash cap) to buy the remaining cups from suppliers and decide whether the deal is feasible and profitable before replying to the buyer.

## 00:00  The order

A shop wants eighty-four ceramic cups by Friday morning. We have a hundred and seventy-one dollars to spend. Can we say yes?

## 00:08  Source documents

Open the order file. Offerdesk reads the buyer email, the stock sheet, and three offers. This demo replays a saved extraction from the free Groq API.

## 00:18  Inventory

Click the stock reference. We have thirty-four cups, but eight belong to another customer. That leaves twenty-six available, so we need fifty-eight more.

## 00:28  Delivery

Sage has a tempting price. But look at the delivery column. They only promise to ship on Friday. We need the cups by Friday morning, so we leave Sage out.

## 00:38  Supply risk

What if Flint drops out? Remove that offer. Even buying every available carton from Orchard would leave us ten cups short.

## 00:46  Purchase plan

Restore Flint. The local solver checks whole packs and charges each supplier's fee once. Four cartons and ten singles cost a hundred and sixty-eight dollars. We have three dollars left.

## 00:57  Founder inputs

Cash alone can be misleading. At our proposed price of three dollars and forty cents, the existing stock adds fifty-two dollars to our costs. Our estimated margin falls short of the twenty-five percent target.

## 01:10  Counteroffer

I can try three fifty per cup. The profit estimate rises to seventy-four dollars before overhead and taxes. The purchasing plan stays the same. No second model request.

## 01:22  Human checkpoint

The new price works on paper. I still need the buyer to accept it, and both suppliers to confirm arrival. I check my assumptions and choose to ask for clarification.

## 01:32  Decision record

I save the evidence, the calculation, and my open questions in a local note. Offerdesk has sent no messages and placed no orders.

## 01:41  Conflicting records

Here is a second order. Two stock reports disagree. Offerdesk leaves stock blank. The founder can see exactly which count would change the answer.

## 01:50  Negotiation

Suppose the lower count is right. We can buy seven more units for twenty-eight dollars. Compare a smaller order of nineteen against the original thirty-two under both stock counts.

## 02:01  Decision boundary

The original order stays on hold. Ask the warehouse to verify stock, then ask the buyer about a smaller delivery. Only the founder can decide what to offer.

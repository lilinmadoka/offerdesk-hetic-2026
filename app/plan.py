"""Minimum new cash for one SKU with firm quotes. All money is in cents."""
from itertools import product

def plan(facts):
    q, available, budget = (facts[k] for k in ('need','available','cash_limit'))
    if not all(type(n) is int and n >= 0 for n in (q,available,budget)) or q == 0:
        raise ValueError("Invalid order or stock")
    gap = max(0, q-available)
    offers = facts['quotes']
    if not 1 <= len(offers) <= 3:
        raise ValueError("Expected 1 to 3 offers")
    choices=[]
    for offer in offers:
        if offer is None:
            choices.append([(0,0,0)])
            continue
        size,price,fee,low,high=offer
        if not all(type(n) is int and n >= 0 for n in offer) or not size or not 1 <= low <= high:
            raise ValueError("Invalid offer")
        last=min(high,max(low,(gap+size-1)//size))
        if last-low>500:
            raise ValueError("Quote range too large")
        choices.append([(0,0,0)]+[(n*price+fee,n*size,n) for n in range(low,last+1)])
    best=None
    if len(choices)==3 and len(choices[0])*len(choices[1])*len(choices[2])>1_000_000:
        raise ValueError("Too many combinations")
    for legs in product(*choices):
        units=sum(x[1] for x in legs)
        if units<gap: continue
        key=(sum(x[0] for x in legs),units, [x[2] for x in legs])
        if best is None or key<best: best=key
    return dict(gap=gap, cash=best[0] if best else None,
                packs=best[2] if best else [0]*len(offers),
                decision='hold' if not best or best[0]>budget else 'review')

"""Optional, local order economics. Cent amounts and integer basis points."""
from itertools import product

def _terms(data, stock):
    if not isinstance(data, dict):
        raise ValueError('Invalid margin settings')
    def integer(key, low=0, high=10**10):
        x=data.get(key)
        if type(x) is not int or not low <= x <= high:
            raise ValueError('Invalid '+key)
        return x
    price=integer('price',1)
    unit_cost=integer('unit_cost') if stock else 0
    target=integer('target',0,9999)
    if type(data.get('reuse')) is not bool or data.get('priority') not in ('target','cash','cost','extras'):
        raise ValueError('Check the surplus policy or purchase priority')
    return price,unit_cost,target,data['reuse'],data['priority']

def _covers(offers,gap):
    # Use only covers that cannot be reduced by a pack or a whole minimum lot.
    # This prevents padding purchases to manipulate a blended cost.
    choices=[]
    for quote in offers:
        legs=[(0,0,0,0,0)]
        if quote and gap:
            size,price,fee,lo,hi=quote
            end=min(hi,max(lo,(gap+size-1)//size))
            if end-lo>500:
                raise ValueError('Too many pack counts')
            for count in range(lo,end+1):
                removable=(count if count==lo else 1)*size
                legs.append((count, count*size, count*price, fee, removable))
        choices.append(legs)
    volume=1
    for options in choices:
        volume*=len(options)
    if volume>1_000_000:
        raise ValueError('Too many combinations')
    for legs in product(*choices):
        units=sum(l[1] for l in legs)
        extra=units-gap
        if extra<0 or any(l[0] and l[4]<=extra for l in legs):
            continue
        yield (tuple(l[0] for l in legs),units,sum(l[2] for l in legs),sum(l[3] for l in legs))

def compare(facts):
    need=facts['need']
    stock=min(need,facts['available'])
    gap=need-stock
    price,unit_cost,target,reuse,priority=_terms(facts['economics'],stock)
    revenue=need*price
    stock_cost=stock*unit_cost
    cap=facts['cash_limit']
    best={}
    ranks={}
    single=[]
    def offer(label,rank,row):
        if label not in ranks or rank<ranks[label]:
            best[label]=row
            ranks[label]=rank
    for counts,units,goods,fees in _covers(facts['quotes'],gap):
        extra=units-gap
        cash=goods+fees
        # Round the entire residual lot once, half up. Never credit freight.
        residual=(2*goods*extra+units)//(2*units) if units else 0
        cost=stock_cost+cash-(residual if reuse else 0)
        profit=revenue-cost
        reaches=profit*10000>=target*revenue
        divisor=need*(10000-target)
        floor=max(1,(cost*10000+divisor-1)//divisor)
        row=dict(packs=list(counts),cash=cash,extra=extra,goods=goods,fees=fees,
                 residual=residual,cost=cost,profit=profit,floor=floor,
                 meets=reaches,affordable=cash<=cap)
        if sum(n>0 for n in counts)==1:
            single.append(row)
        key=(cash,extra,counts)
        offer('cash',key,row)
        if reaches:
            offer('target',key,row)
        if cash<=cap:
            offer('cost',(cost,)+key,row)
            offer('extras',(extra,cash,counts),row)
    if not best:
        return None
    if priority=='target':
        selected='target' if best.get('target',{}).get('affordable') else ('cost' if 'cost' in best else 'cash')
    else:
        selected=priority if priority in best else 'cash'
    chosen=best[selected]
    # Find the smallest number of reusable units for this same split, taking
    # cent rounding into account. None means even full carryover falls short.
    required=max(0,stock_cost+chosen['cash']-revenue*(10000-target)//10000)
    minimum=0
    if required:
        minimum=None
        if chosen['residual']>=required:
            denominator=2*chosen['goods']
            numerator=(2*required-1)*(gap+chosen['extra'])
            minimum=(numerator+denominator-1)//denominator
    return dict(price=price,stock=stock,unit_cost=unit_cost,stock_cost=stock_cost,
                minimum_reuse=minimum,single=sorted(single,key=lambda r:r['cash']),
                revenue=revenue,target=target,reuse=reuse,plans=best,selected=selected)

def apply_margin(facts,base):
    """Merge a selected scenario into the review without changing the cash-only solver."""
    econ=compare(facts)
    if not econ:
        return base
    row=econ['plans'][econ['selected']]
    result=dict(gap=base['gap'],cash=row['cash'],packs=row['packs'],economics=econ,
                decision='review' if row['affordable'] and row['meets'] else 'hold')
    if not row['affordable']:
        result['increase']=row['cash']-facts['cash_limit']
    if result['decision']=='review':
        result['risks']=[]
        for i,n in enumerate(row['packs']):
            if not n:continue
            quotes=facts['quotes'].copy()
            quotes[i]=None
            alt=compare({**facts,'quotes':quotes})
            if not alt:
                issue='supply'
            elif 'cost' not in alt['plans']:
                issue='cash'
            elif not alt['plans']['cost']['meets']:
                issue='margin'
            else:
                continue
            result['risks'].append(dict(index=i,issue=issue))
    return result

"""Local changes and follow-up questions for an order reviewer."""
from plan import plan

def review(facts):
    result = plan(facts)
    gap, cash = result['gap'], result['cash']
    quotes = facts['quotes']
    if cash is None:
        capacity = sum(q[0]*q[4] for q in quotes if q)
        result['shortfall'] = gap - capacity
    elif cash > facts['cash_limit']:
        result['increase'] = cash - facts['cash_limit']
    elif gap:
        # Identify suppliers whose loss takes a feasible order over budget or out of reach.
        risks = []
        for i, count in enumerate(result['packs']):
            if not count:
                continue
            rest = quotes.copy()
            rest[i] = None
            alt = plan({**facts, 'quotes': rest})
            if alt['decision'] == 'hold':
                risks.append({'index':i, 'cash':alt['cash']})
        result['risks'] = risks
    return result


def draft(obj, text):
    """Keep partial quotes visible for manual completion, outside the strict study scoring."""
    from evidence import amount, parse, units

    vendors, missing = {}, {}
    for name, terms in obj['vendors'].items():
        if terms.get('exclude') or all(terms.get(k) is not None for k in ('size','price','max')):
            vendors[name] = terms
            continue
        # Use the same name and line validation as an excluded quote, but display
        # every known numeric field and require the user to fill the empty cells.
        vendors[name] = {'line':terms['line'], 'exclude':'incomplete'}
        missing[name] = [None if value is None else convert(value) for value,convert in (
            (terms.get('size'),units),(terms.get('price'),amount),(terms.get('fee',0),amount),
            (terms.get('min',1),units),(terms.get('max'),units))]
    raw = parse({**obj,'vendors':vendors}, text)
    raw['quotes'].update(missing)
    return raw

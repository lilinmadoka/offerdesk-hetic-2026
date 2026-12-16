"""Extract quote terms with source line numbers. All rules use the order text alone."""
from decimal import Decimal, InvalidOperation
import re

TASK = """Read one USD order. Extract facts, never choose vendors. Return just one JSON object:
{"need":[value,line],"available":[value,line],"budget":[value,line],"vendors":{"name":{"line":number,"size":units per pack,"price":USD per pack,"fee":flat USD,"max":pack limit,"min":pack minimum}}}
Values use dollars, NOT cents. Line numbers refer to the source below.
need = full quantity ordered by the customer, before applying any inventory. Use the buyer line only. available = stated free stock or on-hand less damaged and reserved. Do not subtract twice. budget = spending limit. If any one value is missing or conflicting use [null,null] for that field.
Use one exact name key for EACH supplier, even if unnecessary or too expensive. For withdrawn offers, unknown pack sizes or uncertain arrival when timing is in question, use {"line":number,"exclude":"withdrawn/size/arrival"} with the relevant line. Dispatch alone cannot prove arrival. Otherwise assume timely delivery. Singles have size 1. 'Only', 'up to' and 'left' are maxima. Omit min unless a minimum is stated. Omit fee if unspecified. Keep vendors regardless of the buyer's demand or shortage."""

def lines(text):
    return [s.strip() for s in text.splitlines() if s.strip()]

def prompt(text):
    return TASK + '\n' + '\n'.join(f'{i} | {s}' for i,s in enumerate(lines(text), 1))

def amount(value):
    if type(value) not in (int, float, str):
        raise ValueError('Expected USD amount')
    try:
        n = Decimal(str(value)) * 100
        if not n.is_finite() or not 0 <= n <= 10**12 or n != int(n):
            raise ValueError('Invalid USD amount')
        return int(n)
    except InvalidOperation as exc:
        raise ValueError('Invalid USD amount') from exc

def units(value, low=1):
    if type(value) is not int or not low <= value <= 10**9:
        raise ValueError('Expected whole units')
    return value

def parse(obj, text):
    src = lines(text)
    def source(i):
        if type(i) is not int or not 1 <= i <= len(src):
            raise ValueError('Missing source line')
        return src[i-1]
    raw = {'quotes':{}, 'sources':{}, 'reasons':{}}
    for key, field in [('need','need'), ('available','available'), ('budget','cash_limit')]:
        value, line = obj[key]
        if value is None:
            raw[field] = None
            continue
        sentence = source(line)
        raw['sources'][field] = line
        raw[field] = amount(value) if key=='budget' else units(value, int(key=='need'))
        if key=='need' and not re.search(r'(?<![\d.])'+str(value)+r'(?!\d)',sentence.replace(',','')):
            raw[field] = None
    raw['need_source'] = source(raw['sources']['need']) if raw['need'] is not None else ''
    vendors = obj['vendors']
    if not isinstance(vendors,dict) or not 1 <= len(vendors) <= 3:
        raise ValueError('Expected one to three vendors')
    for name, entry in vendors.items():
        if not name.strip() or name not in source(entry['line']):
            raise ValueError('Vendor name missing on cited line')
        raw['sources'].setdefault('quotes',{})[name]=entry['line']
        if entry.get('exclude'):
            raw['quotes'][name] = None
            raw['reasons'][name] = str(entry['exclude'])
            continue
        raw['quotes'][name] = [units(entry['size']), amount(entry['price']), amount(entry.get('fee',0)),
                               units(entry.get('min',1)), units(entry['max'])]
    return raw

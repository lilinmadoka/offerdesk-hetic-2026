"""Recover locally verifiable terms while leaving unsupported fields for review."""
import re
from evidence import lines, amount, units

def withdrawal(name, line, src, locations):
    """Anchor the statement itself, and its sender when on an adjacent line."""
    sender = re.compile(r'(?:update(?:\s+\d\d?:\d\d)?\s+from|from|发件人)\s*[:：]?\s*'
                        + re.escape(name) + r'\s*[:：]?', re.I)
    withdrawn = re.compile(r'\b(?:disregard|withdraw(?:n)?|retract(?:ed)?|cancel(?:led|ed)?)\b|撤回|作废|撤销', re.I)
    def statement(s):
        s=re.sub(r'(?:暂无|没有|未提供|无)新报价','',s)
        return withdrawn.search(s) and not re.search(
            r"\b(?:not|never|don.t|if|isn.t|hasn.t)\b|未撤回|没有撤回|不要|改为|新报价|改报|重新报价|(?:new|replacement|revised) (?:quote|price|offer)|\?",s,re.I)
    if not 1 <= line <= len(src):
        return None
    body=src[line-1]
    if re.search(r'(?<![a-zA-Z0-9_])'+re.escape(name)+r'(?![a-zA-Z0-9_])',body) and statement(body):
        return line
    # Only associate a tightly structured sender with that same document's body.
    first=line if sender.fullmatch(body) else line-1
    if not 1 <= first < len(src) or not sender.fullmatch(src[first-1]):
        return None
    if not isinstance(locations,list) or len(locations)!=len(src):
        return None
    a,b=locations[first-1:first+1]
    if not (isinstance(a,dict) and isinstance(b,dict) and isinstance(a.get('file'),str) and a['file']==b.get('file')):
        return None
    # Two different uploads may share a basename. Require forward line order.
    start=re.fullmatch(r'Line (\d+)',str(a.get('at')))
    end=re.fullmatch(r'Line (\d+)',str(b.get('at')))
    if not start or not end or int(end[1])<=int(start[1]):
        return None
    if not (a['file'].lower().endswith(('.txt','.md','.eml')) and statement(src[first])):
        return None
    if re.match(r'^(?:please\s+)?(?:disregard (?:our|my|the) (?:earlier |previous )?(?:quote|offer)|(?:we|i) (?:hereby )?(?:withdraw|retract) (?:our|my)|请忽略我方|我方撤回)',src[first],re.I):
        return [first,first+1]
    return None


def released_stock(src, cited, proposed):
    """Reconcile a single physical count with a later, explicitly linked QA release."""
    count = re.compile(
        r'(?:(?:warehouse|inventory|stock count)\s*[/:-]\s*)?'
        r'(\d{1,9}) (?:units? |pieces? )?on hand,? including (\d{1,9}) in quarantine\.'
        r' (?:none reserved|no reservations)\.?', re.I)
    release = re.compile(
        r'(?:QA(?: signoff)?|quality control)\s*[/:-]\s*'
        r'(\d{1,9}) of (?:those |the )?(\d{1,9})(?: quarantined (?:units|pieces))? '
        r'(?:are|is) (?:now )?(?:cleared|released) for sale\.?'
        r'(?: The rest remain blocked\.)?', re.I)
    # Other inventory records may refer to a different count or supersede this one.
    evidence = [(n, line) for n, line in enumerate(src, 1)
                if re.search(r'\b(?:warehouse|inventory|stock|quarantine|quarantined|reserved|'
                             r'on hand|free|QA|quality control|released|cleared|damaged|allocated)\b', line, re.I)]
    if len(evidence) != 2:
        return None
    (i, original), (j, update) = evidence
    a, b = count.fullmatch(original), release.fullmatch(update)
    if not a or not b or cited not in (i, j):
        return None
    total, held = map(int, a.groups())
    freed, previous = map(int, b.groups())
    if previous != held or not 0 < freed <= held <= total:
        return None
    net = total - held + freed
    if proposed not in (total - held, net):
        return None
    return net, [i, j], f'{total} − {held} + {freed} = {net}'


def draft(obj, text, locations=None):
    src=lines(text)
    def valid(n):
        return type(n) is int and 1<=n<=len(src)
    raw={'quotes':{},'sources':{},'reasons':{}}
    for key,field in [('need','need'),('available','available'),('budget','cash_limit')]:
        raw[field]=None
        try:
            value,line=obj.get(key) or (None,None)
            if value is None or not valid(line):
                continue
            v=amount(value) if key=='budget' else units(value,int(key=='need'))
            if key=='available':
                release=released_stock(src,line,v)
                if release:
                    v,line,raw['stock_math']=release
            groups=buyer_lots(src[line-1]) if key=='need' else None
            if groups:
                a,b=groups
                if a*b!=v:continue
                raw['calculation']=f'{a} × {b} = {v}'
            elif key=='need' and not re.search(r'(?<![\d.])'+str(v)+r'(?!\d)',src[line-1].replace(',','')):
                change=buyer_change(src,line,v)
                if not change:continue
                line,raw['calculation']=change
            raw['sources'][field]=line
            raw[field]=v
        except (TypeError,ValueError):
            continue
    need_ref=raw['sources'].get('need')
    raw['need_source']='\n'.join(src[n-1] for n in (need_ref if isinstance(need_ref,list) else [need_ref]) if n)
    vendors=obj['vendors']
    if not isinstance(vendors,dict) or not 1<=len(vendors)<=3:
        raise ValueError('Expected one to three vendors')
    for name,terms in vendors.items():
        if not name.strip():
            raise ValueError('Missing vendor name')
        terms=terms if isinstance(terms,dict) else {}
        line=terms.get('line')
        if valid(line) and re.match(re.escape(name)+r'[，,。；;：:]',src[line-1]):
            short=re.sub(r'(?:散件供应|按件供货|可零售|按整箱出售)$','',name)
            if len(short)>=2 and short!=name and short not in vendors and short not in raw['quotes']:
                raw.setdefault('names',{})[short]=name
                name=short
        ref=line if valid(line) and name in src[line-1] else None
        reason=terms.get('exclude')
        if reason=='withdrawn':
            ref=withdrawal(name,line,src,locations) if valid(line) else None
        if not ref or (reason and reason not in ('withdrawn','arrival','size')):
            raw.setdefault('pending',{})[name]='Check the withdrawal and sender' if reason=='withdrawn' else 'Check the quote and source'
            raw['quotes'][name]=[None]*5
            continue
        raw['sources'].setdefault('quotes',{})[name]=ref if reason else quote_references(name,ref,src)
        if reason in (None,'arrival') and isinstance(ref,int):
            late=check_window(src,ref)
            if late:
                buyer,explanation=late
                raw.setdefault('timing',{})[name]=explanation
                raw['sources']['quotes'][name]=[buyer,ref]
                reason='arrival'
        if reason:
            raw['quotes'][name]=None
            raw['reasons'][name]=reason
            continue
        values=[]
        for field,convert,default in [('size',units,None),('price',amount,None),('fee',amount,0),
                                      ('min',units,1),('max',units,None)]:
            try:
                values.append(convert(terms.get(field,default)))
            except (ValueError,TypeError):
                values.append(None)
        if terms.get('max') is None:
            upper=stated_limit(name,src[line-1],values[0])
            if upper and values[3] and upper>=values[3]:
                values[4]=upper
                raw.setdefault('recovered',{})[name]=upper
        refs=raw['sources']['quotes'][name]
        if isinstance(refs,int):
            conversions=normalize_packs(name,src[line-1],values)
            if conversions:
                raw.setdefault('conversions',{})[name]=conversions
        if freight_waiver(name,refs,src,values[2]):
            raw.setdefault('adjustments',{})[name]={'old':values[2],'line':refs[-1]}
            values[2]=0
        raw['quotes'][name]=values
        if None in values:
            raw['reasons'][name]='incomplete'
    return raw


def stated_limit(name, text, size):
    """Recover only explicit stock of a known pack size, never an order minimum."""
    if not size:
        return None
    pack=r'(?:cases?|boxes|box|packs?|cartons?|bundles?|trays?|bags?)'
    count=r'([1-9]\d{0,8})'
    found=re.fullmatch(re.escape(name)+r"(?:\s+(?:has|holds)\s+(?:only\s+)?"+count+
                       r"\s+"+pack+r"\s+of\s+"+str(size)+
                       r"(?:\s+(?:units?|pieces?))?(?:\s+(?:left|available|in stock))?"+
                       r"|\s*(?:现有|仅有|有货)\s*"+count+r"\s*[箱包袋]，?\s*每[箱包袋]\s*"+
                       str(size)+r"\s*[个件份片]?)\s*([，,。.;；].*)?",text,re.I)
    if not found:
        return None
    # A following price or fee is fine. Further counts/conditions require review.
    rest=re.sub(r'(?:USD\s*|\$)\d+(?:\.\d+)?|\d+(?:\.\d+)?\s*美元','',found[3] or '',flags=re.I)
    # Explicit delivery dates describe timing, not a second pack count.
    rest=re.sub(r'保证\s*\d{1,2}月\d{1,2}日(?:到货|送达)|guaranteed (?:arrival )?(?:jan(?:uary)?|feb(?:ruary)?|march|april|may|june|july|august|september|october|november|december) \d{1,2}(?: arrival)?\b','',rest,flags=re.I)
    if re.search(r'\d|\b(?:but|except|if|reserved|pending|damaged|backorder|sold|minimum|maximum|incoming|allocated|unavailable)\b|预留|在途|起订|破损|待定|已售|仅供',rest,re.I):
        return None
    return int(found[1] or found[2])


def buyer_change(src,line,value):
    """Only corroborate an explicit final delta against a unique matching buyer total."""
    update=src[line-1]
    if re.search(r'\b(?:not|if|unless|pending|proposed|draft|may|might|could|tentative|cancelled)\b|暂|待|拟|若|如果|取消|草稿|[？?]',update,re.I):
        return None
    delta=re.search(r'\b(reduce|decrease|increase) (?:the |our )?(?:signed |confirmed )?(?:order|quantity) by (\d+) (?:units|pieces|items)\b|'
                    r'(减少|增加|追加)\s*(\d+)\s*[件份个张本]',update,re.I)
    if not delta or not re.search(r'\b(?:buyer|customer|signed|confirmed)\b|客户|买方|签字',update,re.I):
        return None
    if len(re.findall(r'\b(?:reduce|decrease|increase)\b|减少|增加|追加',update,re.I))!=1:
        return None
    po=r'(?:\bPO\s*#?|订单|确认单)\s*([0-9]{2,})'
    ids=re.findall(po,update,re.I)
    if len(ids)!=1:
        return None
    candidates=[]
    for i,s in enumerate(src[:line-1],1):
        if re.findall(po,s,re.I)!=ids or re.search(r'forecast|history|void|obsolete|superseded|取消|作废|预计|历史',s,re.I):
            continue
        if not re.search(r'buyer|signed|customer|客户|采购确认单',s,re.I):continue
        for n in re.findall(r'(?:we need|order quantity|confirmed total|订购量|总共要|确认数量)\s*[:：]?\s*(\d+)(?![\d.,]\d)',s,re.I):
            candidates.append((i,int(n)))
    if len(candidates)!=1:return None
    i,base=candidates[0]
    diff=int(delta[2] or delta[4])
    sign=-1 if (delta[1] or delta[3]).lower() in ('reduce','decrease','减少') else 1
    if base+sign*diff==value:
        return [i,line],f'{base} {"+" if sign>0 else "−"} {diff} = {value}'


def quote_references(name, ref, src):
    """Show related vendor terms for inspection. Do not merge their prices."""
    prefix=re.compile(r'^(?:from\s+|发件人[:：]\s*)?'+re.escape(name)+r'(?![A-Za-z0-9_])',re.I)
    term=re.compile(r'\b(?:price|stock|shipping|freight|delivery|available|maximum|minimum|cases?|cartons?|packs?|USD|update|revised)\b|[$箱包件价运费仓供库更正]',re.I)
    related={ref}
    for n,text in enumerate(src,1):
        if prefix.match(text) and term.search(text):
            related.add(n)
    return sorted(related) if len(related)>1 else ref


def freight_waiver(name, refs, src, fee):
    """An explicit shipping-only correction must not cancel other charges."""
    if not fee or not isinstance(refs,list):return False
    old=' '.join(src[i-1] for i in refs[:-1])
    if not re.search(r'freight|shipping|shipment|运费',old,re.I):return False
    if re.search(r'handling|packing fee|surcharge|insurance|service fee|杂费|服务费|包装费|手续费',old,re.I):return False
    notice=src[refs[-1]-1]
    statement=(r'(?:from\s+)?'+re.escape(name)+
       r'(?:\s*(?:update|correction|更正|补充说明)?\s*[:：]\s*)'
       r'(?:(?:shipping|freight) is (?:now )?(?:complimentary|waived|free)(?: for this order)?[.!]?'
       r'(?:\s+(?:the )?(?:case )?price,? (?:size and available quantity|and quantity) (?:are )?unchanged[.]?)?'
       r'|(?:本单免运费|现决定免除全部运费)(?:[，。](?:箱价、装箱规格和可供数量均不变|价格和数量不变))?。?)')
    return bool(re.fullmatch(statement,notice,re.I))


def normalize_packs(name,text,terms):
    """Translate explicit piece constraints only where pack size and selling unit agree."""
    size,price,fee,minimum,maximum=terms
    changes=[]
    if not size or size<=1 or not text.startswith(name):
        return changes
    if not re.search(rf'(?:case pack|pack size|(?:cases?|boxes|cartons?|packs?) (?:of|holds?))\s*[:：]?\s*{size}\b|每[箱包盒袋]\s*{size}\s*[件个份张]',text,re.I):
        return changes
    if not re.search(r'full (?:cases|boxes|cartons|packs)|cannot be split|no loose|整[箱包盒袋]|不拆',text,re.I):
        return changes
    if re.search(r'\b(?:except|if|optional|discount|tier|previous|old|historical|waiver)\b|若|如果|折扣|原价|原报|阶梯',text,re.I):
        return changes
    # These patterns do not accept numbers expressed in boxes, cases or lots.
    high=re.findall(r'(?:allocation|up to|at most|max(?:imum)?|limit of)\s*:?\s*(\d+)\s*(?:pieces|units)\b|(?:最高配额(?:是|为)?|最多(?:分配|供货|供应)?|上限(?:为)?)\s*(\d+)\s*[件份个张]',text,re.I)
    low=re.findall(r'(?:at least|minimum(?: of)?|min)\s*:?\s*(\d+)\s*(?:pieces|units)\b|(?:最少订|起订量(?:为)?|至少购买)\s*(\d+)\s*[件份个张]',text,re.I)
    per=re.findall(r'(?:USD\s*|\$)(\d+(?:\.\d{1,2})?)\s*(?:per (?:individual )?(?:piece|unit)\b|each\b)|每件\s*(\d+(?:\.\d{1,2})?)\s*美元',text,re.I)
    for field,match in [(4,high),(3,low)]:
        if len(match)!=1:continue
        value=int(''.join(match[0]))
        if not 0<value<=10**9:continue
        packs=value//size if field==4 else (value+size-1)//size
        # Never replace a stricter explicit cap or lower an independent minimum.
        current=terms[field]
        if current not in (None,value,packs,1 if field==3 else None):
            packs=(min if field==4 else max)(packs,current)
        if current!=packs or packs==0:
            terms[field]=packs or None
        label='Maximum' if field==4 else 'Minimum'
        changes.append(f'{label} {value} units · {size} per pack · {packs} whole packs')
    if len(per)==1:
        unit=amount(''.join(per[0]))
        if unit and price in (unit,unit*size) and unit*size<=10**12:
            terms[1]=unit*size
            changes.append(f'Unit price ${unit/100:.2f} × {size} = ${unit*size/100:.2f} per pack')
    return changes


_MONTHS='January February March April May June July August September October November December'.split()
_DAY=re.compile(r'\b('+'|'.join(_MONTHS)+r')\s+(\d{1,2})\b|\b(\d{1,2})\s+('+'|'.join(_MONTHS)+r')\b|(\d{1,2})月(\d{1,2})日',re.I)
_CLOCK=r'(?<![0-9])(?:[01]?\d|2[0-3])(?::[0-5]\d|时(?:[0-5]?\d分)?)'
_PERIOD=re.compile(r'('+_CLOCK+r')\s*(?:to|through|and|至|到|[-–—~])\s*('+_CLOCK+r')',re.I)

def calendar_day(s):
    dates=_DAY.findall(s)
    if len(dates)!=1 or re.search(r'\b(?:am|pm|UTC|GMT|EST|CET|PST|EDT|PDT)\b|上午|下午|时区|\b20\d\d\b',s,re.I):
        return None
    m,d,d2,m2,mc,dc=dates[0]
    return (int(mc) if mc else 1+_MONTHS.index((m or m2).title()),int(d or d2 or dc))

def minutes(t):
    h,*m=re.findall(r'\d+',t)
    return int(h)*60+int(m[0] if m else 0)

def check_window(src,ref):
    """Only compare a dated delivery window with a unique same-day buyer cutoff."""
    quote=src[ref-1]
    window=_PERIOD.findall(quote)
    if len(window)!=1 or not re.search(r'(?:delivery|arrival|guaranteed) window|保证.*(?:到货|送达|签收)',quote,re.I):
        return None
    day=calendar_day(quote)
    start,end=map(minutes,window[0])
    if not day or start>end:return None
    deadlines=[]
    for i,line in enumerate(src,1):
        if i==ref:continue
        for part in re.split(r'(?<=[.。;；])\s*',line):
            if not re.search(r'(?:delivery must|must arrive|receipt deadline|deliver (?:before|by)|arrival required)|(?:要求|须|最迟).*(?:到货|送到|送达|签收)',part,re.I):
                continue
            clocks=re.findall(_CLOCK,part)
            if len(clocks)!=1 or not calendar_day(part):continue
            if not re.search(r'before|\bby\b|deadline|之前|前|最迟',part,re.I):continue
            deadlines.append((i,calendar_day(part),minutes(clocks[0]),bool(re.search(r'before|前',part,re.I))))
    if len(deadlines)!=1:return None
    i,date,cutoff,strict=deadlines[0]
    if day==date and (end>cutoff or (strict and end==cutoff)):
        relation='before' if strict else 'by'
        return i,f'Window ends {end//60:02}:{end%60:02} · required {relation} {cutoff//60:02}:{cutoff%60:02}.'
    return None


def buyer_lots(text):
    """Read an explicit number of identical groups of single items on the buyer line."""
    if not re.search(r'\b(?:buyer|order|customer)\b|订购|买方|客户',text,re.I):return None
    if re.search(r'\b(?:estimate|draft|cancelled|optional|proposed)\b|曾订|作废|预计|取消|草案',text,re.I):return None
    pairs=re.findall(r'\b(\d+)\s+(?:displays|sets|groups|bundles|cartons|boxes|packs)\s+of\s+(\d+)(?![.\d])|'
                     r'(\d+)\s*([组套箱包]).{0,40}?每\4\s*(\d+)\s*[件份个张]',text,re.I)
    if len(pairs)!=1:return None
    x,y,x2,_,y2=pairs[0]
    a,b=int(x or x2),int(y or y2)
    return a,b

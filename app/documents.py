"""Local text import. Return normalized lines and a separate local source map."""
import base64
import binascii
import csv
from email import policy
from email.parser import BytesParser
from io import StringIO
from pathlib import Path

class InputError(ValueError):
    pass

def rows(name, data):
    suffix=Path(name).suffix.lower()
    if suffix=='.eml':
        msg=BytesParser(policy=policy.default).parsebytes(data)
        part=msg.get_body(preferencelist=('plain',))
        if not part or part.get_content_type()!='text/plain':
            raise InputError('Use an email with a plain text body or paste its text.')
        text=part.get_content(errors='strict')
        if msg.get('Subject'):
            yield 'Subject', 'Subject: '+' '.join(str(msg['Subject']).split())
    elif suffix in ('.csv','.tsv','.txt','.md'):
        text=data.decode('utf-8-sig')
    else:
        raise InputError('Supported files are TXT, MD, plain-text EML, CSV and TSV.')
    if '\0' in text:
        raise InputError('Use UTF-8 text without binary content.')
    if suffix in ('.csv','.tsv'):
        reader=csv.reader(StringIO(text,newline=''), delimiter=',' if suffix=='.csv' else '\t',strict=True)
        headers=[' '.join(h.split()) for h in next(reader,[])]
        if len(headers)<2 or not all(headers) or len(set(h.casefold() for h in headers))!=len(headers):
            raise InputError('The table needs distinct, non-empty column headings.')
        for values in reader:
            if not any(v.strip() for v in values):
                continue
            if len(values)!=len(headers):
                raise InputError(f'Check the column count at row {reader.line_num}.')
            fields=[f'{h}: {" ".join(v.split()) or "[blank]"}' for h,v in zip(headers,values)]
            yield f'Row {reader.line_num}', ' · '.join(fields)
    else:
        for n,line in enumerate(text.splitlines(),1):
            if line.strip():
                yield f'Line {n}',line.strip()

def assemble(files):
    if not 1<=len(files)<=8:
        raise InputError('Choose one to eight files.')
    content=[]
    locations=[]
    for name,data in files:
        if len(data)>128*1024:
            raise InputError('Each file must be 128 KiB or smaller.')
        start=len(content)
        try:
            for location,line in rows(name,data):
                content.append(line)
                locations.append({'file':name,'at':location})
        except (UnicodeError,LookupError,csv.Error) as exc:
            raise InputError('Check file encoding and table quoting. Use UTF-8 for text files.') from exc
        if len(content)==start:
            raise InputError('A file contains no readable records.')
    text='\n'.join(content)
    if len(text)>4000:
        raise InputError('The combined text exceeds 4,000 characters. Keep the relevant rows for one SKU.')
    return {'text':text,'locations':locations}

def imported(data):
    try:
        files=[]
        for item in data['files']:
            name=item['name']
            if not isinstance(name,str) or not name.strip() or len(name)>255:
                raise InputError('Check the file names.')
            files.append((name,base64.b64decode(item['bytes'],validate=True)))
    except (KeyError,TypeError,binascii.Error) as exc:
        raise InputError('Invalid file upload.') from exc
    return assemble(files)

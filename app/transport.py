"""Project-specific HTTPS transport. No proxy or credential is stored on disk."""
import json
import re
import math
import socket
import ssl
import time
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, Request, build_opener, HTTPRedirectHandler

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

def connection(proxy=None):
    # None follows env / macOS system settings. Direct is an explicit opt-out.
    settings=None if proxy is None else ({} if proxy=='direct' else {'https':proxy})
    return build_opener(NoRedirect(),ProxyHandler(settings))

def request(client,url,auth,data=None,timeout=75):
    started=time.monotonic()
    info={'http':0,'issue':None}
    body={}
    try:
        req=Request(url,data=data,headers={'User-Agent':'Offerdesk/0.1','Content-Type':'application/json',**auth})
        try:
            res=client.open(req,timeout=timeout)
        except HTTPError as exc:
            res=exc
        with res:
            http=info['http']=res.getcode()
            for k in ('retry-after','x-ratelimit-remaining-tokens','x-ratelimit-remaining-requests','x-ratelimit-reset-tokens'):
                if k in res.headers: info[k]=res.headers[k]
            raw=res.read()
            try:
                obj=json.loads(raw)
                if isinstance(obj,dict):body=obj
                else:info['issue']='unexpected_response'
            except (ValueError,UnicodeError):
                info['issue']='edge_1010' if b'error code: 1010' in raw else 'non_json_response'
            if http!=200:
                err=body.get('error',{})
                err=err if isinstance(err,dict) else {}
                msg=str(err.get('message','')).lower()
                if http==429:
                    for term in ('OTPM','ITPM','TPM','OTPD','ITPD','TPD','RPM','RPD'):
                        if term.lower() in msg:
                            info['limit_scope']=term
                            break
                    for k in ('limit','used','requested'):
                        m=re.search(r'\b'+k+r' ([0-9]{1,10})\b',msg)
                        if m:info[k]=int(m[1])
                    delay=re.search(r'try again in ([0-9.]+)s',msg)
                    if delay:info['delay_seconds']=delay[1]
                    if 'capacity' in msg:info['limit_scope']='capacity'
                    if 'rate_limit_exceeded'==err.get('code'):info['rate_limited']=True
                if 'user location is not supported' in msg:info['issue']='unsupported_location'
                elif 'json_validate_failed'==err.get('code'):info['issue']='invalid_model_json'
                elif not info['issue']:
                    info['issue']={400:'bad_request',401:'authentication',403:'access_denied',429:'rate_limit',503:'unavailable'}.get(http,'http_error')
    except (URLError,OSError,HTTPException) as exc:
        cause=getattr(exc,'reason',exc)
        info['issue']=('tls' if isinstance(cause,ssl.SSLError) else 'dns' if isinstance(cause,socket.gaierror)
                       else 'timeout' if isinstance(cause,TimeoutError) else 'refused' if isinstance(cause,ConnectionRefusedError)
                       else 'transport')
        if isinstance(cause,OSError): info['errno']=cause.errno
    info['seconds']=round(time.monotonic()-started,3)
    return info,body


def pace(info,usage):
    """Wait for used tokens to refill even when the returned balance looks high."""
    def number(field, fallback):
        value=str(info.get(field,''))
        return float(value) if re.fullmatch(r'[0-9]{1,9}(?:[.][0-9]+)?',value) else fallback
    remaining=number('x-ratelimit-remaining-tokens', 0)
    refill=max(usage.get('total_tokens',0),3700-remaining)
    # This project's Groq Free account also enforces 1000 output tokens/minute.
    # Include hidden reasoning. A single long answer may exceed one window.
    output=usage.get('completion_tokens',0)
    drain=math.ceil(output*60/1000)+2
    return max(10, drain, math.ceil(refill*60/8000)+1,
               number('retry-after',0),number('delay_seconds',0)+1)

import re,http.cookiejar,urllib.request,urllib.parse,time,json
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
def mk():
    cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    return cj,op
H={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml','Accept-Language':'en-US,en;q=0.9','Accept-Encoding':'identity'}
def req(op,url,data=None,extra=None):
    hh=dict(H)
    if extra: hh.update(extra)
    r=urllib.request.Request(url,data=data,headers=hh,method='POST' if data is not None else 'GET')
    try:
        with op.open(r,timeout=45) as f: return f.status,f.read().decode('utf-8','replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode('utf-8','replace')
    except Exception as e: return 0,repr(e)
def inputs(b):
    d={}
    for m in re.finditer(r'<input[^>]*>',b):
        a=dict(re.findall(r'([\w\-:.=]+)="([^"]*)"',m.group(0)))
        if a.get('name'): d[a['name']]=a.get('value','')
    return d
def getreal(op,url,want='email'):
    for i in range(8):
        st,b=req(op,url); print(' GET',i,st,len(b),want in inputs(b),flush=True)
        if st==200 and want in inputs(b): return b
        m=re.search(r"'cookie':'([^']+)'",b); ddc=m.group(1) if m else None
        fs=inputs(b)
        if 'adsddtoken' not in fs or not ddc:
            time.sleep(3); continue
        sep='&' if '?' in url else '?'
        f2=dict(fs); f2['YWRzZGRjb29raWU=']=ddc
        st2,b2=req(op,url+sep+'adsddcaptcha=1',urllib.parse.urlencode(f2).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':url})
        print(' POST2',i,st2,len(b2),want in inputs(b2),flush=True)
        if st2==200 and want in inputs(b2): return b2
        if st2==200 and len(b2)>10000: return b2
        time.sleep(3)
    return None
for url in ['https://www.paypal.com/authflow/password-recovery/?country.x=US&locale.x=en_US',
            'https://www.paypal.com/signin/forgot-password?country.x=US&locale.x=en_US',
            'https://www.paypal.com/authflow/recovery/?country.x=US&locale.x=en_US']:
    print('#### URL',url,flush=True)
    cj,op=mk(); b=getreal(op,url)
    if not b: print(' NOFORM',flush=True); continue
    print(' FIELDS',list(inputs(b))[:20],flush=True)
    txt=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',b))
    print(' SNIP',txt[:300],flush=True)
    print(' HAS hcap','hcaptcha' in b.lower(),flush=True)
    acts=re.findall(r'<form[^>]*action="([^"]+)"',b)
    print(' ACTIONS',acts[:4],flush=True)
    fs=inputs(b)
    for k in list(fs):
        if re.search(r'email',k,re.I): fs[k]='sharpstudentdocuments@gmail.com'
    if 'email' not in ' '.join(fs): 
        # add email guess
        pass
    act=acts[0] if acts else url
    au='https://www.paypal.com'+act if act.startswith('/') else act
    st,x=req(op,au,urllib.parse.urlencode(fs).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':url,'X-Requested-With':'XMLHttpRequest'})
    print(' SUBMIT',st,len(x),'hcap','hcaptcha' in x.lower(),flush=True)
    print('  RESPINPUTS',list(inputs(x)),flush=True)
    print('  RESPTXT',re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',x))[:400],flush=True)
    break
print('DONE')

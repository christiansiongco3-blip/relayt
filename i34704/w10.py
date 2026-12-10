import re,http.cookiejar,urllib.request,urllib.parse,time,random
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
H={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml,application/json','Accept-Language':'en-US,en;q=0.9','Accept-Encoding':'identity'}
def req(url,data=None,extra=None):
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
def isreal(b): return ('login_email' in b) or ('name="email"' in b) or ('login_password' in b)
def ddcookie(b):
    m=re.search(r"'cookie':'([^']+)'",b)
    return m.group(1) if m else None
def attempt():
    url='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
    for i in range(16):
        st,b=req(url)
        real=isreal(b) and len(b)>6000
        print('IT',i,'GET',st,len(b),'real' if real else '',flush=True)
        if real: return b
        ddc=ddcookie(b); fs=inputs(b)
        if fs and 'adsddtoken' in fs:
            payload=dict(fs)
            # method1: no cookie
            st1,b1=req(url+'&adsddcaptcha=1',urllib.parse.urlencode(payload).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':url})
            print('  P1',st1,len(b1),'real' if isreal(b1) and len(b1)>6000 else '',flush=True)
            if isreal(b1) and len(b1)>6000: return b1
            if ddc:
                p2=dict(fs); p2['YWRzZGRjb29raWU=']=ddc
                st2,b2=req(url+'&adsddcaptcha=1',urllib.parse.urlencode(p2).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':url})
                print('  P2',st2,len(b2),'real' if isreal(b2) and len(b2)>6000 else '',flush=True)
                if isreal(b2) and len(b2)>6000: return b2
                # chained: if b2 is new dd page, post again
                ddc2=ddcookie(b2)
                if ddc2:
                    p3=dict(inputs(b2)); p3['YWRzZGRjb29raWU=']=ddc2
                    st3,b3=req(url+'&adsddcaptcha=1',urllib.parse.urlencode(p3).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':url})
                    print('  P3',st3,len(b3),'real' if isreal(b3) and len(b3)>6000 else '',flush=True)
                    if isreal(b3) and len(b3)>6000: return b3
        time.sleep(2+random.random()*3)
    return None
b=attempt()
if not b: print('FAIL'); raise SystemExit
print('GOT',len(b),flush=True)
for l in re.findall(r'href="([^"]+)"',b):
    if re.search(r'forgot|trouble|reset|recover',l,re.I): print('LINK',l[:180],flush=True)
for rurl in ['https://www.paypal.com/authflow/password-recovery/?country.x=US&locale.x=en_US','https://www.paypal.com/authflow/password-recovery/']:
    st,x=req(rurl); print('REC',rurl[-40:],st,len(x),'real' if isreal(x) else '',flush=True)
    if isreal(x): print('  F',list(inputs(x))[:12],flush=True)
# email step
fs=inputs(b); fs.pop('login_password',None); fs['login_email']='sharpstudentdocuments@gmail.com'
act=re.search(r'<form[^>]*action="([^"]+)"',b); act=act.group(1).replace('&amp;','&') if act else '/signin'
au='https://www.paypal.com'+act if act.startswith('/') else act
st,x=req(au,urllib.parse.urlencode(fs).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':'https://www.paypal.com/signin','X-Requested-With':'XMLHttpRequest'})
print('EMAIL',st,len(x),'PW' if 'login_password' in x else '','HCAP' if 'hcaptcha' in x.lower() else '',flush=True)
print('DONE')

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
def dd(b,url):
    m=re.search(r"'cookie':'([^']+)'",b); ddc=m.group(1) if m else None
    fs=inputs(b)
    return ddc,fs
def getreal(url,tag):
    for i in range(14):
        st,b=req(url)
        if st==200 and ('login_email' in b or ('PWD' in b)):
            print(tag,'REAL',i,st,len(b),flush=True); return b
        if st==200 and ('name="email"' in b or 'name="login_email"' in b) and len(b)>6000:
            print(tag,'REAL2',i,st,len(b),flush=True); return b
        ddc,fs=dd(b,url)
        if 'adsddtoken' in fs and ddc:
            sep='&' if '?' in url else '?'
            f2=dict(fs); f2['YWRzZGRjb29raWU=']=ddc
            st2,b2=req(url+sep+'adsddcaptcha=1',urllib.parse.urlencode(f2).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':url})
            print(tag,'POST2',i,st2,len(b2),'REAL' if ('login_email' in b2 or 'name="email"' in b2) and len(b2)>6000 else '',flush=True)
            if st2==200 and ('login_email' in b2) : return b2
            if st2==200 and 'name="email"' in b2 and len(b2)>6000: return b2
        time.sleep(2+random.random()*3)
    return None
SIGN='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
b=getreal(SIGN,'SIGN')
if not b: print('SIGNFAIL'); raise SystemExit
print('SIGNLEN',len(b),flush=True)
# links
links=re.findall(r'href="([^"]+)"',b)
for l in links:
    if re.search(r'forgot|trouble|reset|recover|help|problem',l,re.I): print('LINK',l[:180],flush=True)
# recovery variants in cleared session
for rurl in ['https://www.paypal.com/authflow/password-recovery/?country.x=US&locale.x=en_US',
             'https://www.paypal.com/password-reset',
             'https://www.paypal.com/signin/forgot-password?country.x=US&locale.x=en_US']:
    st,x=req(rurl); print('REC',rurl[:50],st,len(x),flush=True)
    fs=inputs(x)
    if fs: print('  FIELDS',list(fs)[:15],flush=True)
    if st==200 and 'hcaptcha' not in x.lower() and fs:
        txt=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',x)); print('  TXT',txt[:250],flush=True)
# submit email on signin
fs=inputs(b)
act=re.search(r'<form[^>]*action="([^"]+)"',b); act=act.group(1).replace('&amp;','&') if act else '/signin'
fs.pop('login_password',None); fs['login_email']='sharpstudentdocuments@gmail.com'
au='https://www.paypal.com'+act if act.startswith('/') else act
st,x=req(au,urllib.parse.urlencode(fs).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':SIGN,'X-Requested-With':'XMLHttpRequest'})
print('EMAIL',st,len(x),'PW' if 'login_password' in x else '','HCAP' if 'hcaptcha' in x.lower() else '',flush=True)
print('EMAILFIELDS',list(inputs(x))[:12],flush=True)
print('DONE')

import re,http.cookiejar,urllib.request,urllib.parse,time
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
H={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml','Accept-Language':'en-US,en;q=0.9','Accept-Encoding':'identity'}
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
SIGN='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
b=None
for i in range(8):
    st,b=req(SIGN)
    if st==200 and 'login_email' in b: break
    m=re.search(r"'cookie':'([^']+)'",b); ddc=m.group(1) if m else None
    fs=inputs(b)
    if 'adsddtoken' not in fs or not ddc: time.sleep(3); continue
    f2=dict(fs); f2['YWRzZGRjb29raWU=']=ddc
    st2,b2=req(SIGN+'&adsddcaptcha=1',urllib.parse.urlencode(f2).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':SIGN})
    print('POST2',st2,len(b2),'login_email' in b2,flush=True)
    if st2==200 and 'login_email' in b2: b=b2; break
    time.sleep(3)
if not b or 'login_email' not in b: print('FAIL'); raise SystemExit
print('GOT form',len(b),flush=True)
links=re.findall(r'href="([^"]+)"',b)
for l in links:
    if re.search(r'forgot|trouble|reset|recover|help|problem|password',l,re.I): print('LINK',l[:200],flush=True)
# onclick / data-url
for m in re.finditer(r'(forgot|trouble|reset|recover)[^<>{}]{0,120}',b,re.I):
    print('CTX',m.group(0)[:160],flush=True)
# The buttons
for m in re.finditer(r'<a [^>]*>[^<]*(?:trouble|forgot|help|reset)[^<]*</a>',b,re.I):
    print('A',m.group(0)[:300],flush=True)
open('/tmp/sign.html','w').write(b)
print('LEN',len(b),'DONE',flush=True)

import re,http.cookiejar,urllib.request,urllib.parse,time
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
H={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml','Accept-Language':'en-US,en;q=0.9','Accept-Encoding':'identity'}
def req(url,data=None,extra=None):
    hh=dict(H)
    if extra: hh.update(extra)
    r=urllib.request.Request(url,data=data,headers=hh,method='POST' if data is not None else 'GET')
    try:
        with op.open(r,timeout=45) as f: return f.status,f.read().decode('utf-8','replace'),f.url
    except urllib.error.HTTPError as e: return e.code,e.read().decode('utf-8','replace'),url
    except Exception as e: return 0,repr(e),url
def inputs(b):
    d={}
    for m in re.finditer(r'<input[^>]*>',b):
        a=dict(re.findall(r'([\w\-:.]+)="([^"]*)"',m.group(0)))
        if a.get('name'): d[a['name']]=a.get('value','')
    return d
SIGN='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
b=None
for i in range(8):
    st,x,u=req(SIGN)
    print('SIGN',i,st,len(x),'login_email' in x,flush=True)
    if st==200 and 'login_email' in x: b=x; break
    f=inputs(x)
    if 'adsddtoken' in f:
        st2,x2,u2=req(SIGN+'&adsddcaptcha=1&YWRzZGRjYXB0Y2hh=1',urllib.parse.urlencode(f).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':SIGN})
        print('SIGNPOST',i,st2,len(x2),'login_email' in x2,flush=True)
        if st2==200 and 'login_email' in x2: b=x2; break
    time.sleep(4)
if not b: print('SIGNFAIL'); 
else:
    open('/tmp/sign.html','w').write(b)
    links=re.findall(r'href="([^"]+)"',b)
    cand=[l for l in links if re.search(r'forgot|trouble|reset|recover|problem',l,re.I)]
    print('LINKS',cand[:8],flush=True)
    for l in cand[:6]:
        u='https://www.paypal.com'+l if l.startswith('/') else l
        st,x,uu=req(u.replace('&amp;','&'))
        print('LNK',st,len(x),u[:120],flush=True)
        print('  SNIP',re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',x))[:220],flush=True)
        open('/tmp/lnk.html','w').write(x)
for url in ['https://www.paypal.com/authflow/password-recovery/?country.x=US&locale.x=en_US','https://www.paypal.com/authflow/password-recovery/']:
    st,x,u=req(url); print('REC',st,len(x),url,flush=True)
    print('  BODYSTART',re.sub(r'\s+',' ',x)[:300],flush=True)
    print('  INPUTS',list(inputs(x))[:15],flush=True)
    open('/tmp/rec.html','w').write(x)
print('DONE')

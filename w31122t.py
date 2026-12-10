import re,http.cookiejar,urllib.request,urllib.parse,base64,time,sys
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
cj=http.cookiejar.CookieJar()
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
H={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml','Accept-Language':'en-US,en;q=0.9'}
SIGNIN='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
def req(url,data=None,extra=None):
    hh=dict(H)
    if extra: hh.update(extra)
    r=urllib.request.Request(url,data=data,headers=hh,method='POST' if data is not None else 'GET')
    try:
        with op.open(r,timeout=40) as f: return f.status,f.read().decode('utf-8','replace'),f.url
    except urllib.error.HTTPError as e: return e.code,e.read().decode('utf-8','replace'),url
    except Exception as e: return 0,repr(e),url
def inputs(b):
    d={}
    for m in re.finditer(r'<input[^>]*>',b):
        a=dict(re.findall(r'([\w=]+)="([^"]*)"',m.group(0)))
        if a.get('name'): d[a['name']]=a.get('value','')
    return d
def ddcookie():
    for c in cj:
        if c.name=='datadome': return c.value
    return ''
st,b,u=req(SIGNIN)
print('GET',st,len(b),'login_email' in b,flush=True)
if st==200 and 'login_email' in b:
    print('PASS_FREE'); open('login_ok.html','w').write(b); sys.exit()
f=inputs(b)
if 'adsddtoken' not in f: print('NOFIELDS',list(f)[:5]); sys.exit()
act=re.search(r'<form[^>]*action="([^"]+)"',b)
action=(act.group(1) if act else '/signin').replace('&amp;','&')
dc=ddcookie(); print('DDCOOKIE_LEN',len(dc),flush=True)
for i in range(4):
    f['YWRzZGRjb29raWU=']=dc
    st2,b2,u2=req('https://www.paypal.com'+action if action.startswith('/') else action, urllib.parse.urlencode(f).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':SIGNIN})
    print('POST',i,st2,len(b2),'login_email' in b2,flush=True)
    if st2==200 and 'login_email' in b2: print('PASSED'); open('login_ok.html','w').write(b2); break
    nf=inputs(b2)
    if 'adsddtoken' in nf:
        f=nf
        a2=re.search(r'<form[^>]*action="([^"]+)"',b2); action=(a2.group(1) if a2 else '/signin').replace('&amp;','&')
        m2=re.search(r"'cookie':'([^']+)'",b2)
        dc=m2.group(1) if m2 else ddcookie()
        print(' retry cookie',len(dc),flush=True)
    else:
        print(' nofields',list(nf)[:5]); break
print('DONE')

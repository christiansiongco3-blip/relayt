import re,http.cookiejar,urllib.request,urllib.parse,time,json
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
URL='https://www.paypal.com/authflow/password-recovery/?country.x=US&locale.x=en_US'
st,b=req(URL); print('GET',st,len(b),'ddtoken' in b,flush=True)
m=re.search(r"'cookie':'([^']+)'",b); ddc=m.group(1) if m else None
fs=inputs(b); print('DDfields',list(fs)[:8],flush=True)
if ddc:
    f2=dict(fs); f2['YWRzZGRjb29raWU=']=ddc
    st,b=req(URL+'&adsddcaptcha=1',urllib.parse.urlencode(f2).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':URL})
    print('POST2',st,len(b),flush=True)
print('INPUTS',json.dumps({k:v for k,v in inputs(b).items()})[:800],flush=True)
print('FORMS',re.findall(r'<form[^>]*>',b)[:5],flush=True)
print('DD?',('adsddtoken' in b),'hcap',('hcaptcha' in b.lower()),flush=True)
txt=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',b))
print('TXT',txt[:800],flush=True)
open('/tmp/rec.html','w').write(b)
print('DONE')

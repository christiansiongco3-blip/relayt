import re,http.cookiejar,urllib.request,urllib.parse,time
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
H={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml','Accept-Language':'en-US,en;q=0.9','Accept-Encoding':'identity'}
def req(url,data=None,extra=None):
    hh=dict(H)
    if extra: hh.update(extra)
    r=urllib.request.Request(url,data=data,headers=hh,method='POST' if data is not None else 'GET')
    try:
        with op.open(r,timeout=45) as f: return f.status,f.read().decode('utf-8','replace'),dict(f.headers)
    except urllib.error.HTTPError as e: return e.code,e.read().decode('utf-8','replace'),dict(e.headers)
    except Exception as e: return 0,repr(e),{}
url='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
st,b,h=req(url); print('GET',st,len(b),flush=True)
print('LEN',len(b),flush=True)
print('BODY',b[:6000].replace('\n',' '),flush=True)
print('SETCOOKIE',[k for k in h if k.lower()=='set-cookie'],flush=True)
for c in cj: print('CJ',c.name,'=',str(c.value)[:40],flush=True)
print('DONE')

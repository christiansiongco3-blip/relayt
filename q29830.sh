#!/bin/bash
rm -f out.log
python3 - <<'PY' 2>&1 | tee out.log
import http.cookiejar, urllib.request, urllib.parse, re
B='https://www.'+'paypal.com'
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def go(url,data=None,extra=None):
    h={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml','Accept-Language':'en-US,en;q=0.9','Origin':B}
    if extra: h.update(extra)
    if data is not None:
        h['Content-Type']='application/x-www-form-urlencoded'
        if isinstance(data,dict): data=urllib.parse.urlencode(data).encode()
    req=urllib.request.Request(url,data=data,headers=h,method='POST' if data is not None else 'GET')
    try:
        with op.open(req,timeout=40) as f: return f.status,f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace')
    except Exception as e: return 0,str(e)
def fields(txt):
    d={}
    for m in re.finditer(r'<input[^>]*>',txt):
        t=m.group(0); n=re.search(r'name="([^"]+)"',t); v=re.search(r'value="([^"]*)"',t)
        if n: d[n.group(1)]=v.group(1) if v else ''
    return d
u=B+'/signin/forgotpassword?country.x=US&locale.x=en_US'
st,t=go(u); print('GET',st,len(t),'adsdd',('adsdd' in t.lower()))
f=fields(t); print('F',list(f))
st,t=go(u+'&adsddcaptcha=1',f); print('POSTdd',st,len(t),'email',('login_email' in t or 'email' in t.lower()),'adsdd',('adsdd' in t.lower()))
open('forgot.html','w').write(t)
print('INPUTS',re.findall(r'<input[^>]*name="([^"]+)"',t)[:20])
print('FORMS',re.findall(r'<form[^>]*action="([^"]*)"',t)[:10])
print('CAPTCHA',('captcha' in t.lower()),'title',re.findall(r'<title>([^<]*)</title>',t)[:1])
print(t[:600].replace('\n',' '))
PY

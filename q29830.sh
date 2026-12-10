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
U=B+'/signin?country.x=US&locale.x=en_US'
st,t=go(U); f=fields(t); st,t=go(U+'&adsddcaptcha=1',f); print('signin DD',st,len(t),'emailbox',('login_email' in t),'cookies',[c.name for c in cj])
# now try forgot with cookies
for p in ['/signin/forgotpassword?country.x=US&locale.x=en_US','/authflow/forgotpassword/','/signin/forgotpassword']:
    s2,t2=go(B+p); low=t2.lower()
    print('==',p,'st',s2,'len',len(t2),'adsdd',('adsdd' in low),'email',('login_email' in low),'cap',('captcha' in low))
    open('f2_'+re.sub(r'\W+','_',p)[:30]+'.html','w').write(t2)
PY

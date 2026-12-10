#!/bin/bash
rm -f out.log
python3 - <<'PY' 2>&1 | tee out.log
import http.cookiejar, urllib.request, re
B='https://www.'+'paypal.com'
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def go(url):
    h={'User-Agent':UA,'Accept':'text/html','Accept-Language':'en-US,en;q=0.9'}
    try:
        req=urllib.request.Request(url,headers=h)
        with op.open(req,timeout=40) as f: return f.status,f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace')
    except Exception as e: return 0,str(e)
for p in ['/authflow/forgotpassword/','/signin/forgotpassword?country.x=US&locale.x=en_US','/forgotpassword','/signin?country.x=US&locale.x=en_US&runRedirect=true&redirectMeTo=/authflow/forgotpassword/']:
    u=B+p; st,t=go(u); low=t.lower()
    print('==',p,'st',st,'len',len(t),'adsdd',('adsdd' in low),'email',('login_email' in low or 'email' in low and 'forgot' in low),'captcha',('captcha' in low),'title',re.findall(r'<title>([^<]*)</title>',t)[:1])
    open('fp_'+re.sub(r'\W+','_',p)[:40]+'.html','w').write(t)
PY

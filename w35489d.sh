#!/bin/bash
exec > w35489d.log 2>&1
python3 - <<'PY'
import urllib.request,urllib.parse,json
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36","Accept":"text/html,*/*"}
class NR(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**k): return None
op=urllib.request.build_opener(NR)
def req(url,hdr=None):
    h=dict(UA)
    if hdr:h.update(hdr)
    r=urllib.request.Request(url,headers=h)
    try:
        with op.open(r,timeout=30) as x: return x.status,dict(x.headers),x.read().decode('utf-8','ignore')
    except urllib.error.HTTPError as e:
        try: return e.code,dict(e.headers),e.read().decode('utf-8','ignore')
        except Exception: return e.code,{}, ''
    except Exception as e: return 0,{},"ERR:"+str(e)
B="https://trans-bfm.tw.coupang.com"
for p in ["/oauth2/authorization/keycloak","/oauth2/authorization/okta"]:
    s,h,b=req(B+p)
    print("####",p,s,h.get("Location"))
    print("SETCOOKIE",h.get("Set-Cookie"))
loc=None
s,h,b=req(B+"/oauth2/authorization/okta"); loc=h.get("Location")
print("OKTA_LOC",loc)
if loc and loc.startswith("https://"):
    s,h,b=req(loc); print("OKTA_PAGE",s,len(b))
    print(b[:2500].replace("\n"," "))
    import re
    hrefs=re.findall(r'href="([^"]+)"',b)
    print("HREFS",[x for x in hrefs if 'sign' in x.lower() or 'regist' in x.lower() or 'help' in x.lower()][:10])
    print("SIGNUPTXT", [x for x in ["Sign up","sign up","Create account","Register","Forgot password"] if x.lower() in b.lower()])
    print("FORMS",re.findall(r'<form[^>]*>',b)[:3])
for u in ["https://coupang.okta.com/.well-known/openid-configuration","https://coupang.okta.com/signin/register","https://coupang.okta.com/oauth2/default/.well-known/openid-configuration"]:
    s,h,b=req(u); print("OKTAU",u,s,len(b),b[:160].replace("\n"," "))
print("DONE")
PY
echo DONE2

#!/bin/bash
exec > w35489f.log 2>&1
python3 - <<'PY'
import urllib.request,urllib.parse,re
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36","Accept":"text/html,*/*"}
class NR(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**k): return None
op=urllib.request.build_opener(NR)
def req(url,hdr=None,data=None):
    h=dict(UA)
    if hdr:h.update(hdr)
    b=None
    if data is not None: b=urllib.parse.urlencode(data).encode(); h["Content-Type"]="application/x-www-form-urlencoded"
    r=urllib.request.Request(url,data=b,headers=h)
    try:
        with op.open(r,timeout=30) as x: return x.status,dict(x.headers),x.read().decode('utf-8','ignore')
    except urllib.error.HTTPError as e:
        try: return e.code,dict(e.headers),e.read().decode('utf-8','ignore')
        except Exception: return e.code,{}, ''
    except Exception as e: return 0,{},"ERR:"+str(e)
def head(tag,s,h,b,n=200):
    print("###",tag,s,len(b),"LOC",h.get("Location"),"CT",h.get("Content-Type")); print(b[:n].replace("\n"," "))
# xauth.tw reachability matrix
for p in ["/auth/realms/trans/.well-known/openid-configuration","/auth/realms/trans","/auth/realms/seller/.well-known/openid-configuration","/auth/realms/trans/protocol/openid-connect/token","/auth/realms/trans/protocol/openid-connect/auth?client_id=parcel_app&response_type=code&scope=openid&redirect_uri=https%3A%2F%2Ftrans-bfm.tw.coupang.com%2Flogin%2Foauth2%2Fcode%2Fkeycloak"]:
    for hd in [None,{"Referer":"https://trans-bfm.tw.coupang.com/login"},{"User-Agent":"Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/124 Mobile"}]:
        s,h,b=req("https://xauth.tw.coupang.com"+p,hdr=hd); head("TW "+p+" "+str(bool(hd)),s,h,b,120)
# global hosts
for B in ["https://trans-bfm.coupang.com","https://tms-api.coupang.com","https://trans-bfm.coupangdev.com"]:
    for p in ["/","/login","/api/actuator/health","/oauth2/authorization/keycloak"]:
        s,h,b=req(B+p); head("G "+B+p,s,h,b,180)
# registrations on global xauth with parcel_app + guessed redirects
for ru in ["https://trans-bfm.coupang.com/login/oauth2/code/keycloak","https://tms-api.coupang.com/login/oauth2/code/keycloak","https://trans-bfm.tw.coupang.com/login/oauth2/code/keycloak"]:
    u="https://xauth.coupang.com/auth/realms/trans/protocol/openid-connect/registrations?client_id=parcel_app&response_type=code&scope=openid&redirect_uri="+urllib.parse.quote(ru)
    s,h,b=req(u); print("REGLOG",ru,s,len(b),"TITLE",b.split("<title>")[1].split("</title>")[0] if "<title>" in b else "?")
    print("REGSNIP",re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',b))[:300])
    print("REGLINK",re.findall(r'href="[^"]*regist[^"]*"',b)[:2])
# okta register config context
s,h,b=req("https://coupang.okta.com/signin/register")
import urllib.parse as up
d=up.unquote(b)
for kw in ["registrationEnabledForSignInWidget","registrationEnabled","selfService","registrationFlow","registerUrl","registration"]:
    m=[x.start() for x in re.finditer(kw,d)]
    if m:
        i=m[0]; print("OKTAK",kw,d[max(0,i-80):i+120].replace("\n"," "))
print("DONE")
PY
echo DONE2

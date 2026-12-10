#!/bin/bash
exec > w35489c.log 2>&1
python3 - <<'PY'
import urllib.request,urllib.parse,json,base64,http.cookiejar
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36","Accept":"*/*"}
cj=http.cookiejar.CookieJar()
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def req(url,data=None,hdr=None):
    h=dict(UA)
    if hdr: h.update(hdr)
    b=None
    if data is not None:
        b=urllib.parse.urlencode(data).encode(); h["Content-Type"]="application/x-www-form-urlencoded"
    r=urllib.request.Request(url,data=b,headers=h)
    try:
        with urllib.request.urlopen(r,timeout=30) as x: return x.status,dict(x.headers),x.read().decode('utf-8','ignore')
    except urllib.error.HTTPError as e:
        try: return e.code,dict(e.headers),e.read().decode('utf-8','ignore')
        except Exception: return e.code,{}, ''
    except Exception as e: return 0,{},"ERR:"+str(e)
def show(tag,s,h,b,n=2500):
    print("#### "+tag,s,len(b))
    print("LOC",h.get("Location")); print("CT",h.get("Content-Type"))
    print(b[:n].replace("\n"," "))
B="https://trans-bfm.tw.coupang.com"
for p in ["/oauth2/authorization/keycloak","/oauth2/authorization/okta","/oauth2/authorization/handyman","/?loginType=keycloak"]:
    s,h,b=req(B+p); show("OA "+p,s,h,b,600)
    loc=h.get("Location")
    if loc and "xauth" in loc:
        s2,h2,b2=req(loc); show("KC-FORM from "+p,s2,h2,b2,3000)
        import re
        print("FORMS", re.findall(r'<form[^>]*>', b2)[:2])
        print("HIDDEN", re.findall(r'<input[^>]*>', b2)[:12])
        print("HASREG","register" in b2.lower(),"PKCE","code_challenge" in b2.lower())
# realm json
for r in ("trans","seller"):
    s,h,b=req("https://xauth.coupang.com/auth/realms/"+r)
    try:
        j=json.loads(b); print("REALM",r,{k:j.get(k) for k in ("realm","registrationAllowed","registrationEmailAsUsername","editUsernameAllowed","bruteForceProtected","otpPolicyType","loginWithEmailAllowed","duplicateEmailsAllowed","sslRequired","verifyEmail")})
    except Exception as e: print("REALMERR",r,s,b[:200])
    s,h,b=req("https://xauth.coupang.com/auth/realms/"+r+"/protocol/openid-connect/registrations?client_id=wing&response_type=code&scope=openid&redirect_uri="+urllib.parse.quote("https://wing.coupang.com/sso/login"))
    show("REG "+r,s,h,b,1200)
# signup/join surface probes
cands=[]
for hst in ["https://flex.coupang.com","https://flex.tw.coupang.com","https://trans-bfm.tw.coupang.com","https://tms-api.tw.coupang.com"]:
    for p in ["/","/signup","/join","/register","/app/join","/api/signup"]:
        cands.append(hst+p)
for u in cands:
    s,h,b=req(u); print("SGN",u,s,len(b),b[:120].replace("\n"," "))
print("DONE")
PY
echo DONE2

#!/bin/bash
exec > w35489g.log 2>&1
python3 - <<'PY'
import urllib.request,urllib.parse,re,http.cookiejar
MUA={"User-Agent":"Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36","Accept":"text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"}
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def req(url,hdr=None,data=None):
    h=dict(MUA)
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
def info(tag,s,h,b):
    print("###",tag,s,len(b),"LOC",h.get("Location"))
    print("TITLE",b.split("<title>")[1].split("</title>")[0] if "<title>" in b else "?")
    print("FORMS",re.findall(r'<form[^>]*>',b)[:3])
    print("HIDDEN",re.findall(r'<input[^>]*>',b)[:14])
    print("REG",re.findall(r'href="[^"]*(regist|sign|join)[^"]*"',b,re.I)[:5])
    print("TXT",re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',b))[:500])
T="https://xauth.tw.coupang.com"
# real flow: trans-bfm.tw redirect
s,h,b=req("https://trans-bfm.tw.coupang.com/oauth2/authorization/keycloak"); print("OA",s,h.get("Location"))
loc=h.get("Location")
if loc:
    s,h,b=req(loc); info("AUTHPAGE",s,h,b)
# direct authz mobile
u=T+"/auth/realms/trans/protocol/openid-connect/auth?response_type=code&client_id=parcel_app&scope=openid&redirect_uri="+urllib.parse.quote("https://trans-bfm.tw.coupang.com/login/oauth2/code/keycloak")
s,h,b=req(u); info("AUTHDIRECT",s,h,b)
# registrations trans tw
for r,cid,ru in [("trans","parcel_app","https://trans-bfm.tw.coupang.com/login/oauth2/code/keycloak"),("seller","wing","https://wing.coupang.com/sso/login")]:
    s,h,b=req(T+"/auth/realms/"+r+"/protocol/openid-connect/registrations?client_id="+cid+"&response_type=code&scope=openid&redirect_uri="+urllib.parse.quote(ru))
    info("REG "+r,s,h,b)
# token grant tests mobile
for cid in ("parcel_app","handyman"):
    s,h,b=req(T+"/auth/realms/trans/protocol/openid-connect/token",data={"grant_type":"client_credentials","client_id":cid,"client_secret":"parcel_secret"})
    print("CC",cid,s,b[:160].replace("\n"," "))
    s,h,b=req(T+"/auth/realms/trans/protocol/openid-connect/token",data={"grant_type":"password","client_id":cid,"username":"test","password":"test"})
    print("PW",cid,s,b[:160].replace("\n"," "))
# try dummy login POST on login-actions if we can get action
u=T+"/auth/realms/trans/protocol/openid-connect/auth?response_type=code&client_id=parcel_app&scope=openid&redirect_uri="+urllib.parse.quote("https://trans-bfm.tw.coupang.com/login/oauth2/code/keycloak")
s,h,b=req(u)
m=re.search(r'<form[^>]*id="kc-form-login"[^>]*action="([^"]+)"',b)
print("ACTION",m.group(1).replace("&amp;","&") if m else None)
if m:
    act=m.group(1).replace("&amp;","&")
    s2,h2,b2=req(act,data={"username":"test","password":"test"}); print("LOGINPOST",s2,len(b2)); print(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',b2))[:300])
print("DONE")
PY
echo DONE2

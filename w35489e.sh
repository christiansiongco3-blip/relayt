#!/bin/bash
exec > w35489e.log 2>&1
python3 - <<'PY'
import urllib.request,urllib.parse,re
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36","Accept":"text/html,*/*"}
def req(url,hdr=None,data=None):
    h=dict(UA)
    if hdr:h.update(hdr)
    b=None
    if data is not None: b=urllib.parse.urlencode(data).encode(); h["Content-Type"]="application/x-www-form-urlencoded"
    r=urllib.request.Request(url,data=b,headers=h)
    try:
        with urllib.request.urlopen(r,timeout=30) as x: return x.status,dict(x.headers),x.read().decode('utf-8','ignore')
    except urllib.error.HTTPError as e:
        try: return e.code,dict(e.headers),e.read().decode('utf-8','ignore')
        except Exception: return e.code,{}, ''
    except Exception as e: return 0,{},"ERR:"+str(e)
# keycloak page w/ correct redirect
for host in ["https://xauth.coupang.com","https://xauth.tw.coupang.com"]:
    u=host+"/auth/realms/trans/protocol/openid-connect/auth?response_type=code&client_id=parcel_app&scope=openid&redirect_uri="+urllib.parse.quote("https://trans-bfm.tw.coupang.com/login/oauth2/code/keycloak")
    s,h,b=req(u); print("KC",host,s,len(b))
    print("TITLE",b.split("<title>")[1].split("</title>")[0] if "<title>" in b else "?")
    print("REGISTERLINK",re.findall(r'href="[^"]*regist[^"]*"',b)[:3])
    print("FORM",re.findall(r'<form[^>]*>',b)[:2])
    print("HIDDEN",re.findall(r'<input[^>]*name="[^"]*"[^>]*>',b)[:10])
    print("SNIP",re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',b))[:400])
# okta register page
s,h,b=req("https://coupang.okta.com/signin/register"); print("OKTAREG",s,len(b))
for kw in ["registration","activationToken","email","domain","policy","oauthClientId","stateHandle","error"]:
    idx=b.lower().find(kw.lower()); print("KW",kw,idx, b[max(0,idx-120):idx+160].replace("\n"," ") if idx>=0 else "")
print("FORMS",re.findall(r'<form[^>]*>',b)[:4])
print("INPUTS",re.findall(r'<input[^>]*>',b)[:10])
print("OKTA_CONFIG", re.findall(r'var okta = \{.{0,800}',b)[:1])
# presign flows
for u in ["https://coupang.okta.com/signin/register?fromURI=%2F","https://coupang.okta.com/api/v1/registration/register","https://coupang.okta.com/api/v1/registration/form"]:
    s,h,b=req(u); print("U",u,s,len(b),b[:250].replace("\n"," "))
print("DONE")
PY
echo DONE2

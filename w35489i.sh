#!/bin/bash
exec > w35489i.log 2>&1
python3 - <<'PY'
import urllib.request,urllib.parse,re
MUA={"User-Agent":"Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36","Accept":"text/html"}
def req(url):
    r=urllib.request.Request(url,headers=MUA)
    try:
        with urllib.request.urlopen(r,timeout=30) as x: return x.status,dict(x.headers),x.read().decode('utf-8','ignore')
    except urllib.error.HTTPError as e:
        try: return e.code,dict(e.headers),e.read().decode('utf-8','ignore')
        except Exception: return e.code,{}, ''
    except Exception as e: return 0,{},"ERR:"+str(e)
u="https://xauth.tw.coupang.com/auth/realms/trans/protocol/openid-connect/auth?response_type=code&client_id=parcel_app&scope=openid&redirect_uri="+urllib.parse.quote("https://trans-bfm.tw.coupang.com/login/oauth2/code/keycloak")
s,h,b=req(u)
i=b.find("isTWDomain"); print("SCRIPT",b[i-100:i+2500])
print("ANCHORS", re.findall(r'<a[^>]*id="sign-up"[^>]*>|<a[^>]*dfs[^>]*>', b)[:5])
print("DFSURLS", sorted(set(re.findall(r'https://dfs[^"\' <]+', b)))[:20])
for p in ["https://dfs.tw.coupang.com/","https://dfs.tw.coupang.com/dfs/quick-flex/sign-up","https://dfs.tw.coupang.com/dfs/quick-flex/sign-up?vendorCode=","https://dfs.tw.coupang.com/dfs/sign-up/v3","https://dfs.tw.coupang.com/dfs/on-boarding/v3","https://dfs.tw.coupang.com/dfs/more/v2/my-vendor-info?vendorCode="]:
    s,h,b=req(p); print("###",p,s,len(b),h.get("Content-Type"),h.get("Location")); print(b[:600].replace("\n"," "))
print("DONE")
PY
echo DONE2

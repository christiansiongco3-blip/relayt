#!/bin/bash
exec > w35489h.log 2>&1
python3 - <<'PY'
import urllib.request,urllib.parse,re
MUA={"User-Agent":"Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36","Accept":"text/html"}
def req(url):
    r=urllib.request.Request(url,headers=MUA)
    try:
        with urllib.request.urlopen(r,timeout=30) as x: return x.status,x.read().decode('utf-8','ignore')
    except urllib.error.HTTPError as e: return e.code,e.read().decode('utf-8','ignore')
    except Exception as e: return 0,"ERR:"+str(e)
for realm,cid,ru in [("trans","parcel_app","https://trans-bfm.tw.coupang.com/login/oauth2/code/keycloak"),("seller","wing","https://wing.coupang.com/sso/login")]:
    u="https://xauth.tw.coupang.com/auth/realms/"+realm+"/protocol/openid-connect/auth?response_type=code&client_id="+cid+"&scope=openid&redirect_uri="+urllib.parse.quote(ru)
    s,b=req(u); print("###",realm,s,len(b))
    # print scripts region around register
    d=b
    for kw in ["isTWDomain","註冊","register","signup","href","location.href","find","尋找"]:
        for m in re.finditer(kw,d):
            i=m.start(); print("KW",kw,"::",d[max(0,i-150):i+250].replace("\n"," ")); break
    print("ALLURLS", sorted(set(re.findall(r'https?://[a-zA-Z0-9._/?=&%:-]+', d)))[:30])
print("DONE")
PY
echo DONE2

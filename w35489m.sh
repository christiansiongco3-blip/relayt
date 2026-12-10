#!/bin/bash
exec > w35489m.log 2>&1
python3 - <<'PY'
import urllib.request,urllib.parse,re,json
MUA={"User-Agent":"Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36","Accept":"application/json, text/plain, */*","Origin":"https://dfs.tw.coupang.com","Referer":"https://dfs.tw.coupang.com/dfs/quick-flex/sign-up","X-Requested-With":"XMLHttpRequest"}
def req(url,data=None,ct=None,method=None):
    h=dict(MUA); b=None
    if data is not None:
        if ct=="json": b=json.dumps(data).encode(); h["Content-Type"]="application/json"
        else: b=urllib.parse.urlencode(data).encode(); h["Content-Type"]="application/x-www-form-urlencoded"
    r=urllib.request.Request(url,data=b,headers=h,method=method)
    try:
        with urllib.request.urlopen(r,timeout=40) as x: return x.status,dict(x.headers),x.read().decode('utf-8','ignore')
    except urllib.error.HTTPError as e:
        try: return e.code,dict(e.headers),e.read().decode('utf-8','ignore')
        except Exception: return e.code,{}, ''
    except Exception as e: return 0,{},"ERR:"+str(e)
B="https://dfs.tw.coupang.com/api"
for vc in ["CP","coupang","Coupang","FLEX","flex","WOW","wow","quick","QFLX"]:
    s,h,b=req(B+"/v2/flex-vendors/by-vendor-code/"+vc); print("VC",vc,s,b[:160].replace("\n"," "))
for body in [{"phoneNumber":"0912345678"},{"phoneNumber":"01012345678"},{"phoneNumber":"0912345678","type":"SIGN_UP"}]:
    for path in ["/verification/v1/sms/send-code","/sign-up/v3/sms-code/send"]:
        s,h,b=req(B+path,data=body,ct="json",method="POST"); print("SMS",path,body,s,b[:200].replace("\n"," "))
for body in [{"loginId":"testabc","password":"Test1234!","confirmPassword":"Test1234!","name":"Test","phoneNumber":"0912345678","vendorCode":"CP"},
             {"loginId":"testabc","password":"Test1234!","confirmPassword":"Test1234!","name":"Test","phoneNumber":"0912345678","smsCode":"123456","vendorCode":"CP"}]:
    s,h,b=req(B+"/sign-up/v3/register/by-vendor",data=body,ct="json",method="POST"); print("REG",body,s,b[:300].replace("\n"," "))
print("DONE")
PY
echo DONE2

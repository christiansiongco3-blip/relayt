#!/bin/bash
exec > w35489n.log 2>&1
python3 - <<'PY'
import urllib.request,urllib.parse,re,json
MUA={"User-Agent":"Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36","Accept":"*/*","Origin":"https://dfs.tw.coupang.com","Referer":"https://dfs.tw.coupang.com/dfs/quick-flex/sign-up","X-Requested-With":"XMLHttpRequest"}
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
D="https://dfs.tw.coupang.com/resources/ui/20260929093313/assets/dummies/"
for p in ["quick-flex/flex-vendor-by-vendor-code-v2.json","sign-up-v3/sign-up-register-success.json","quick-flex/sign-up-v3/sms-code-verification-success.json","quick-flex/sign-up-v3/sms-code-send-success.json"]:
    s,h,b=req(D+p); print("DUMMY",p,s,b[:600].replace("\n"," "))
s,h,js=req("https://dfs.tw.coupang.com/resources/ui/20260929093313/main.js")
for kw in ["Vendor","vendorCode","flex-vendors","by-vendor"]:
    idxs=[m.start() for m in re.finditer(kw,js)]
    print("====",kw,len(idxs))
    seen=0
    for i in idxs:
        seg=js[max(0,i-90):i+130].replace("\n"," ")
        if '/v' in seg and 'e.' in seg:
            print(" ...",seg); seen+=1
            if seen>=6: break
B="https://dfs.tw.coupang.com/api/sign-up/v3/register/by-vendor"
base={"loginId":"testabc","password":"Test1234!","confirmPassword":"Test1234!","name":"Test","phoneNumber":"0912345678","smsCode":"123456","vendorCode":"CP"}
for bd in ["19900101","1990-01-01","1990.01.01"]:
    b=dict(base); b["birthdate"]=bd
    s,h,r=req(B,data=b,ct="json",method="POST"); print("REG",bd,s,r[:280].replace("\n"," "))
print("DONE")
PY
echo DONE2

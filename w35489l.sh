#!/bin/bash
exec > w35489l.log 2>&1
python3 - <<'PY'
import urllib.request,urllib.parse,re,json
MUA={"User-Agent":"Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36","Accept":"*/*"}
def req(url,data=None,ct=None,method=None,hdr=None):
    h=dict(MUA)
    if hdr:h.update(hdr)
    b=None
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
s,h,js=req("https://dfs.tw.coupang.com/resources/ui/20260929093313/main.js")
for kw in ["ApiServer","basePath","apiServer","apiBase","flexDeliveryApiServer","QUICK_FLEX_SIGN_UP_REGISTER_V3","register/by-vendor","GO_FLEX","environment"]:
    idxs=[m.start() for m in re.finditer(re.escape(kw),js)][:2]
    print("====",kw,len(idxs))
    for i in idxs: print(" ...",js[max(0,i-140):i+260].replace("\n"," "))
H={"Origin":"https://dfs.tw.coupang.com","Referer":"https://dfs.tw.coupang.com/dfs/quick-flex/sign-up","Accept":"application/json, text/plain, */*","X-Requested-With":"XMLHttpRequest"}
body={"loginId":"testabc","password":"Test1234!","confirmPassword":"Test1234!","name":"Test","phoneNumber":"01012345678","smsCode":"123456","vendorCode":"CP"}
for u in ["https://dfs.tw.coupang.com/dfs/sign-up/v3/register/by-vendor","https://dfs.tw.coupang.com/sign-up/v3/register/by-vendor","https://dfs.tw.coupang.com/dfs/sign-up/v3","https://tms-api.tw.coupang.com/sign-up/v3/register/by-vendor","https://trans-bfm.tw.coupang.com/sign-up/v3/register/by-vendor"]:
    for ct in ["json",None]:
        s,h,b=req(u,data=body,ct=ct,method="POST",hdr=H); print("POST",u,ct,s,len(b),b[:200].replace("\n"," "))
for u in ["https://dfs.tw.coupang.com/dfs/verification/v1/sms/send-code","https://dfs.tw.coupang.com/verification/v1/sms/send-code"]:
    s,h,b=req(u,data={"phoneNumber":"01012345678"},ct="json",method="POST",hdr=H); print("SMS",u,s,len(b),b[:200].replace("\n"," "))
print("DONE")
PY
echo DONE2

#!/bin/bash
exec > w35489k.log 2>&1
python3 - <<'PY'
import urllib.request,urllib.parse,re,json
MUA={"User-Agent":"Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36","Accept":"*/*"}
def req(url,data=None,ct=None,method=None):
    h=dict(MUA); b=None
    if data is not None:
        if isinstance(data,dict) and ct=="json": b=json.dumps(data).encode(); h["Content-Type"]="application/json"
        else: b=urllib.parse.urlencode(data).encode(); h["Content-Type"]="application/x-www-form-urlencoded"
    r=urllib.request.Request(url,data=b,headers=h,method=method)
    try:
        with urllib.request.urlopen(r,timeout=40) as x: return x.status,dict(x.headers),x.read().decode('utf-8','ignore')
    except urllib.error.HTTPError as e:
        try: return e.code,dict(e.headers),e.read().decode('utf-8','ignore')
        except Exception: return e.code,{}, ''
    except Exception as e: return 0,{},"ERR:"+str(e)
s,h,js=req("https://dfs.tw.coupang.com/resources/ui/20260929093313/main.js"); print("MAIN",s,len(js))
for kw in ['"/dfs/sign-up/v3"','sign-up','signUp','signup.columns','signup:','/sms/','verification','sendSms','phoneNumber','flex-vendors']:
    idxs=[m.start() for m in re.finditer(re.escape(kw),js)]
    print("====",kw,len(idxs))
    for i in idxs[:3]:
        print("   ...",js[max(0,i-180):i+260].replace("\n"," "))
# try signup API
for ct in ["json",None]:
    s,h,b=req("https://dfs.tw.coupang.com/dfs/sign-up/v3",data=({} if ct=="json" else {}),ct=ct,method="POST"); print("SIGNUP",ct,s,len(b),b[:300].replace("\n"," "))
s,h,b=req("https://dfs.tw.coupang.com/dfs/sign-up/v3",data={"phoneNumber":"01012345678","name":"test","password":"Test1234!","confirmPassword":"Test1234!"},ct="json",method="POST"); print("SIGNUP2",s,len(b),b[:300].replace("\n"," "))
print("DONE")
PY
echo DONE2

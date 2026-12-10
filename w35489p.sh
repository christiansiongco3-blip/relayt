#!/bin/bash
exec > w35489p.log 2>&1
python3 - <<'PY'
import urllib.request,urllib.parse,re,json
MUA={"User-Agent":"Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36","Accept":"application/json","Origin":"https://dfs.tw.coupang.com","Referer":"https://dfs.tw.coupang.com/dfs/quick-flex/sign-up","X-Requested-With":"XMLHttpRequest"}
def req(url,data=None,ct="json",method=None,hdr=None):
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
B="https://dfs.tw.coupang.com/api/sign-up/v3/register/by-vendor"
b={"loginId":"f"+str(1234),"password":"Test1234!","confirmPassword":"Test1234!","name":"Test","birthdate":"1990-01-01","phoneNumber":"0912345678","smsCode":"123456","vendorCode":"COU000001"}
extras=[("verificationType","SMS"),("gender","M"),("email","test@test.com"),("appVersion","2.0.64"),("locale","zh-TW"),("deviceType","AOS"),("agreeTerms",True),("carrier","TW")]
for k,v in extras:
    s,h,r=req(B,data=b,method="POST"); print("IT",k,s,r[:240].replace("\n"," "))
    try:
        m=re.search(r'JSON property (\w+)',r)
        if m: b[m.group(1)]=v if not isinstance(v,bool) else True; print("   set",m.group(1),"=",v)
        elif s==200: print("   SUCCESS",r[:300]); break
        else: b[k]=v
    except Exception as e: print("e",e); break
# store final
print("FINALBODY",json.dumps(b))
# providers
UAD={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36","Accept":"text/html"}
def g(url):
    r=urllib.request.Request(url,headers=UAD)
    try:
        with urllib.request.urlopen(r,timeout=25) as x: return x.status,x.read().decode('utf-8','ignore')
    except urllib.error.HTTPError as e:
        try: return e.code,e.read().decode('utf-8','ignore')
        except: return e.code,''
    except Exception as e: return 0,"ERR:"+str(e)
for u in ["https://sms24.me/en/countries","https://anonymsms.com/","https://temp-number.com/","https://receive-sms-free.cc/","https://sms-online.co/","https://quackr.io/"]:
    s,t=g(u); print("PROV",u,s,len(t))
    tw=[x for x in re.findall(r'href="([^"]+)"',t) if 'taiwan' in x.lower() or '/tw' in x.lower()]
    print("  TW",tw[:8])
    nums=re.findall(r'\+886[\d \-]{6,14}|09\d{8}',t)
    print("  N",sorted(set(nums))[:8])
print("DONE")
PY
echo DONE2

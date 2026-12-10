#!/bin/bash
exec > w35489j.log 2>&1
python3 - <<'PY'
import urllib.request,urllib.parse,re
MUA={"User-Agent":"Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Mobile Safari/537.36","Accept":"*/*"}
def req(url):
    r=urllib.request.Request(url,headers=MUA)
    try:
        with urllib.request.urlopen(r,timeout=30) as x: return x.status,x.read().decode('utf-8','ignore')
    except urllib.error.HTTPError as e:
        try: return e.code,e.read().decode('utf-8','ignore')
        except Exception: return e.code,''
    except Exception as e: return 0,"ERR:"+str(e)
s,b=req("https://dfs.tw.coupang.com/dfs/quick-flex/sign-up"); print("INDEX",s,len(b)); print(b)
srcs=re.findall(r'src="([^"]+)"',b); print("SRCS",srcs)
for src in srcs:
    u=urllib.parse.urljoin("https://dfs.tw.coupang.com/resources/ui/20260929093313/",src)
    s2,js=req(u); print("JS",u,s2,len(js))
    for kw in ["/dfs/","sms","otp","phone","sign-up","signup","captcha","auth","password","vendorCode","worker"]:
        m=[x.start() for x in re.finditer(re.escape(kw),js)]
        if m:
            i=m[0]; print("  KW",kw,js[max(0,i-100):i+150].replace("\n"," "))
print("DONE")
PY
echo DONE2

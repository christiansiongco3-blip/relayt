#!/bin/bash
exec > w35489q.log 2>&1
python3 - <<'PY'
import urllib.request,re
MUA={"User-Agent":"Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/124 Mobile Safari/537.36","Accept":"*/*"}
def req(url,hdr=None):
    h=dict(MUA)
    if hdr:h.update(hdr)
    r=urllib.request.Request(url,headers=h)
    try:
        with urllib.request.urlopen(r,timeout=40) as x: return x.status,x.read().decode('utf-8','ignore')
    except urllib.error.HTTPError as e:
        try: return e.code,e.read().decode('utf-8','ignore')
        except: return e.code,''
    except Exception as e: return 0,"ERR:"+str(e)
s,js=req("https://dfs.tw.coupang.com/resources/ui/20260929093313/main.js"); print("JS",s,len(js))
for kw in ["verificationType","marketingConsent","marketing","termsAgree","terms","gender","birthdate","smsCode","signUpQuickFlex"]:
    idxs=[m.start() for m in re.finditer(re.escape(kw),js)][:4]
    print("====",kw,len(idxs))
    for i in idxs: print("  ...",js[max(0,i-160):i+200].replace("\n"," "))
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
s,b=g("https://anonymsms.com/"); print("ANON",s,len(b))
hrefs=re.findall(r'href="([^"]+)"',b); print("CNTR",[x for x in hrefs if 'countr' in x or 'taiwan' in x.lower() or 'korea' in x.lower()][:20])
s,b=g("https://temp-number.com/"); print("TN",s,len(b))
hrefs=re.findall(r'href="([^"]+)"',b); print("TNCNTR",[x for x in hrefs if 'taiwan' in x.lower() or 'from/' in x.lower()][:20])
s,b=g("https://temp-number.com/countries"); print("TN2",s,len(b)); print([x for x in re.findall(r'href="([^"]+)"',b) if 'taiwan' in x.lower()][:10])
print("DONE")
PY
echo DONE2

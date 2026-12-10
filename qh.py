import subprocess,re,time
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
PD="https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
U="mail_api1.seeds.ca"; P="SUABBYQHDK62TD6M"; S="AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o"; A="APP-0DG25441D42344257"
H=["-H","X-PAYPAL-SECURITY-USERID: "+U,"-H","X-PAYPAL-SECURITY-PASSWORD: "+P,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+S,"-H","X-PAYPAL-APPLICATION-ID: "+A,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
def pay(extra):
    return subprocess.run(["curl","-sS","-m","25",AP]+H+["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount=9.00"]+extra,capture_output=True,text=True).stdout
def det(pk):
    return subprocess.run(["curl","-sS","-m","20",PD]+H+["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],capture_output=True,text=True).stdout
variants=[("useCred",["--data-urlencode","sender.useCredentials=true"]),
          ("useCred+fees",["--data-urlencode","sender.useCredentials=true","--data-urlencode","feesPayer=SENDER"]),
          ("useCred+email",["--data-urlencode","sender.useCredentials=true","--data-urlencode","sender.email=info@seeds.ca"])]
for tag,ex in variants:
    r=pay(ex); pk=re.search(r'"payKey":"([^"]+)"',r)
    print("PAY",tag,r[:200].replace("\n"," "))
    if pk:
        k=pk.group(1)
        for i in range(4):
            time.sleep(5); d=det(k); st=re.search(r'"status":"([^"]+)"',d); print("  status",st.group(1) if st else "?",d[:80].replace("\n"," "))
print("END")

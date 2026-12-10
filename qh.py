import subprocess,re,time
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
PD="https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
EP="https://svcs.paypal.com/AdaptivePayments/ExecutePayment"
U="mail_api1.seeds.ca"; P="SUABBYQHDK62TD6M"; S="AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o"; A="APP-0DG25441D42344257"
H=["-H","X-PAYPAL-SECURITY-USERID: "+U,"-H","X-PAYPAL-SECURITY-PASSWORD: "+P,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+S,"-H","X-PAYPAL-APPLICATION-ID: "+A,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
def call(ep,extra):
    return subprocess.run(["curl","-sS","-m","25",ep]+H+["--data-urlencode","requestEnvelope.errorLanguage=en_US"]+extra,capture_output=True,text=True).stdout
def det(pk):
    return call(PD,["--data-urlencode","payKey="+pk])
print("=== status existing ===")
print(det("AP-2Y722145HW8878107")[:150])
print("=== ExecutePayment existing ===")
print(call(EP,["--data-urlencode","payKey=AP-2Y722145HW8878107"])[:300])
# new PAY with variants
def pay(extra):
    return call(AP,["--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount=9.00"]+extra)
for tag,ex in [("feesPayerSENDER",["--data-urlencode","feesPayer=SENDER"]),
               ("senderEmail_info",["--data-urlencode","senderEmail=info@seeds.ca","--data-urlencode","feesPayer=SENDER"]),
               ("senderEmail_mail",["--data-urlencode","senderEmail=mail@seeds.ca"]),
               ("ipn",["--data-urlencode","ipnNotificationUrl=https://example.com/ipn","--data-urlencode","memo=yb"])]:
    r=pay(ex); pk=re.search(r'"payKey":"([^"]+)"',r)
    print("PAY",tag,r[:180].replace("\n"," "))
    if pk:
        k=pk.group(1); print("  exec:",call(EP,["--data-urlencode","payKey="+k])[:160].replace("\n"," "))
        time.sleep(4); d=det(k); st=re.search(r'"status":"([^"]+)"',d); print("  status",st.group(1) if st else "?")
print("BAL",subprocess.run(["curl","-sS","-m","15","https://api-3t.paypal.com/nvp","-d","USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1"%(U,P,S)],capture_output=True,text=True).stdout[-120:])
print("END")

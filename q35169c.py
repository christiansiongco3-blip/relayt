import json,re,subprocess,time
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
PD="https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
EP="https://svcs.paypal.com/AdaptivePayments/ExecutePayment"
PRI="support@yanobeauty.com"
SE={"U":"mail_api1.seeds.ca","P":"SUABBYQHDK62TD6M",
    "S":"AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o","A":"APP-0DG25441D42344257"}
OUT={}
def log(*a): print(*a,flush=True)
def hdr(): return ["-H","X-PAYPAL-SECURITY-USERID: "+SE["U"],"-H","X-PAYPAL-SECURITY-PASSWORD: "+SE["P"],"-H","X-PAYPAL-SECURITY-SIGNATURE: "+SE["S"],"-H","X-PAYPAL-APPLICATION-ID: "+SE["A"],"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
def call(u,e,t=30): return subprocess.run(["curl","-sS","-m",str(t),u]+hdr()+e,capture_output=True,text=True).stdout
def variant(tag, action, secondary, sec_amt, pri_amt="9.00"):
    b=["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType="+action,"--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r",
       "--data-urlencode","receiverList.receiver(0).email="+PRI,"--data-urlencode","receiverList.receiver(0).amount="+pri_amt,"--data-urlencode","receiverList.receiver(0).primary=true",
       "--data-urlencode","receiverList.receiver(1).email="+secondary,"--data-urlencode","receiverList.receiver(1).amount="+sec_amt]
    r=call(AP,b); log("PAY",tag,action,"sec="+secondary+":"+sec_amt,"=>",r[:450].replace("\n"," ")); OUT["pay_"+tag]=r
    mm=re.search(r'"payKey":"([^"]+)"',r)
    if not mm: return
    pk=mm.group(1); log("KEY",tag,pk); OUT["key_"+tag]=pk
    d=call(PD,["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],20)
    log("DETAIL0",tag,d[:500].replace("\n"," "))
    for i in range(8):
        time.sleep(6)
        d=call(PD,["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],20)
        log("DETAIL",tag,d[:500].replace("\n"," "))
        if "COMPLETED" in d:
            log("### COMPLETED",tag,pk); OUT["COMPLETED_"+tag]=pk; break
variant("v1","PAY_PRIMARY","info@yanobeauty.com","0.00")
variant("v2","PAY_PRIMARY","mail@seeds.ca","0.00")
variant("v3","PAY_PRIMARY","info@yanobeauty.com","0.01")
variant("v4","PAY","info@yanobeauty.com","0.00")
json.dump(OUT,open("q35169c_out.json","w"),indent=1)
log("DONE")

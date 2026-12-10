import json, re, subprocess, time
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
PD="https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
EP="https://svcs.paypal.com/AdaptivePayments/ExecutePayment"
R="support@yanobeauty.com"
SE={"U":"mail_api1.seeds.ca","P":"SUABBYQHDK62TD6M",
    "S":"AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o","A":"APP-0DG25441D42344257"}
OUT={}
def log(*a): print(*a,flush=True)
def hdr():
    return ["-H","X-PAYPAL-SECURITY-USERID: "+SE["U"],"-H","X-PAYPAL-SECURITY-PASSWORD: "+SE["P"],
            "-H","X-PAYPAL-SECURITY-SIGNATURE: "+SE["S"],"-H","X-PAYPAL-APPLICATION-ID: "+SE["A"],
            "-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
def call(url, extra, t=30):
    return subprocess.run(["curl","-sS","-m",str(t),url]+hdr()+extra,capture_output=True,text=True).stdout
def pay_variant(tag, action, primary, fees, amt="9.00"):
    b=["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType="+action,
       "--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer="+fees,
       "--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r",
       "--data-urlencode","receiverList.receiver(0).email="+R,
       "--data-urlencode","receiverList.receiver(0).amount="+amt]
    if primary:
        b+=["--data-urlencode","receiverList.receiver(0).primary=true"]
    r=call(AP,b)
    log("PAY",tag,action,"primary="+str(primary),"fees="+fees,"=>",r[:450].replace("\n"," "))
    OUT["pay_"+tag]=r
    mm=re.search(r'"payKey":"([^"]+)"',r)
    if not mm: return None
    pk=mm.group(1); log("KEY",tag,pk); OUT["key_"+tag]=pk
    er=call(EP,["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],25)
    log("EXEC",tag,er[:400].replace("\n"," ")); OUT["exec_"+tag]=er
    for i in range(8):
        d=call(PD,["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],20)
        log("DETAIL",tag,d[:500].replace("\n"," "))
        if "COMPLETED" in d:
            log("### COMPLETED",tag,pk); OUT["COMPLETED_"+tag]=pk; return pk
        time.sleep(6)
    return pk

# chained variants
pay_variant("chain_payprimary_each","PAY_PRIMARY",True,"EACHRECEIVER")
pay_variant("chain_payprimary_sender","PAY_PRIMARY",True,"SENDER")
pay_variant("chain_pay_each","PAY",True,"EACHRECEIVER")
pay_variant("chain_payprim_primary","PAY_PRIMARY",True,"PRIMARYRECEIVER")
pay_variant("chain_pay_primaryfees","PAY",True,"PRIMARYRECEIVER")
json.dump(OUT,open("q35169b_out.json","w"),indent=1)
log("DONE")

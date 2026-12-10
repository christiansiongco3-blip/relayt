import json,re,subprocess,time
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
PD="https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
EP="https://svcs.paypal.com/AdaptivePayments/ExecutePayment"
SE={"U":"mail_api1.seeds.ca","P":"SUABBYQHDK62TD6M","S":"AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o"}
APPS=["APP-0DG25441D42344257","APP-4UM40760X5116022W"]
OUT={}
def log(*a): print(*a,flush=True)
def hdr(a): return ["-H","X-PAYPAL-SECURITY-USERID: "+SE["U"],"-H","X-PAYPAL-SECURITY-PASSWORD: "+SE["P"],"-H","X-PAYPAL-SECURITY-SIGNATURE: "+SE["S"],"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
def call(u,a,e,t=30): return subprocess.run(["curl","-sS","-m",str(t),u]+hdr(a)+e,capture_output=True,text=True).stdout
def run(tag,a,action,pri,pri_amt,sec,sec_amt):
    b=["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType="+action,"--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r",
       "--data-urlencode","receiverList.receiver(0).email="+pri,"--data-urlencode","receiverList.receiver(0).amount="+pri_amt,"--data-urlencode","receiverList.receiver(0).primary=true",
       "--data-urlencode","receiverList.receiver(1).email="+sec,"--data-urlencode","receiverList.receiver(1).amount="+sec_amt]
    r=call(AP,a,b); log("PAY",tag,a[-6:],action,tag,"=>",r[:400].replace("\n"," ")); OUT["pay_"+tag]=r
    mm=re.search(r'"payKey":"([^"]+)"',r)
    if not mm: return
    pk=mm.group(1); log("KEY",tag,pk); OUT["key_"+tag]=pk
    er=call(EP,a,["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],25); log("EXEC",tag,er[:300].replace("\n"," "))
    for i in range(6):
        d=call(PD,a,["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],20)
        log("DETAIL",tag,d[:450].replace("\n"," "))
        if "COMPLETED" in d: log("### COMPLETED",tag,pk); OUT["COMPLETED_"+tag]=pk; break
        time.sleep(6)
S="support@yanobeauty.com"
for app in APPS:
    t=app[-6:]
    run("pri_support_"+t,app,"PAY_PRIMARY",S,"9.00","mail@seeds.ca","0.01")
    run("pri_info_secsupport_"+t,app,"PAY_PRIMARY","info@yanobeauty.com","9.00",S,"9.00")
    run("chainPAY_"+t,app,"PAY",S,"9.00","mail@seeds.ca","0.01")
json.dump(OUT,open("q35169d_out.json","w"),indent=1); log("DONE")

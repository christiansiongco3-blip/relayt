import json,re,subprocess,time
AP="https://svcs.paypal.com/AdaptivePayments/Pay"; PD="https://svcs.paypal.com/AdaptivePayments/PaymentDetails"; EP="https://svcs.paypal.com/AdaptivePayments/ExecutePayment"
SE={"U":"mail_api1.seeds.ca","P":"SUABBYQHDK62TD6M","S":"AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o"}; A="APP-0DG25441D42344257"
S="support@yanobeauty.com"; OUT={}
def log(*a): print(*a,flush=True)
def hdr(): return ["-H","X-PAYPAL-SECURITY-USERID: "+SE["U"],"-H","X-PAYPAL-SECURITY-PASSWORD: "+SE["P"],"-H","X-PAYPAL-SECURITY-SIGNATURE: "+SE["S"],"-H","X-PAYPAL-APPLICATION-ID: "+A,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
def call(u,e,t=30): return subprocess.run(["curl","-sS","-m",str(t),u]+hdr()+e,capture_output=True,text=True).stdout
def run(tag,action,fees,pri,pa,sec,sa):
    b=["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType="+action,"--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer="+fees,"--data-urlencode","cancelUrl=https://e.com/c","--data-urlencode","returnUrl=https://e.com/r",
       "--data-urlencode","receiverList.receiver(0).email="+pri,"--data-urlencode","receiverList.receiver(0).amount="+pa,"--data-urlencode","receiverList.receiver(0).primary=true",
       "--data-urlencode","receiverList.receiver(1).email="+sec,"--data-urlencode","receiverList.receiver(1).amount="+sa]
    r=call(AP,b); log("PAY",tag,action,fees,"=>",r[:380].replace("\n"," ")); OUT["p_"+tag]=r
    m=re.search(r'"payKey":"([^"]+)"',r)
    if not m: return
    pk=m.group(1); log("KEY",tag,pk)
    for i in range(4):
        d=call(PD,["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],20); log("DET",tag,d[:350].replace("\n"," "))
        if "COMPLETED" in d: log("### COMPLETED",tag,pk); OUT["C_"+tag]=pk; break
        time.sleep(5)
run("selfpri","PAY_PRIMARY","EACHRECEIVER","mail@seeds.ca","9.00",S,"9.00")
run("selfpri_pr","PAY_PRIMARY","PRIMARYRECEIVER","mail@seeds.ca","9.00",S,"9.00")
run("suppri_net","PAY_PRIMARY","EACHRECEIVER",S,"9.00","mail@seeds.ca","5.00")
run("suppri_pr","PAY_PRIMARY","PRIMARYRECEIVER",S,"9.00","info@yanobeauty.com","9.00")
run("plain","PAY","EACHRECEIVER",S,"9.00","mail@seeds.ca","0.01")
json.dump(OUT,open("q35169e_out.json","w"),indent=1); log("DONE")

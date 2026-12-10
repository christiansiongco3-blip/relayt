import json,re,subprocess,time
GB="https://api-3t.paypal.com/nvp"; GBS="https://api-3t.sandbox.paypal.com/nvp"
APS="https://svcs.sandbox.paypal.com/AdaptivePayments/Pay"; PDS="https://svcs.sandbox.paypal.com/AdaptivePayments/PaymentDetails"
MI={"U":"mieka_api1.jumpci.com","P":"KLE23JWS47UW8B5W","S":"AHBj96XPvBqvVuWAGbdfIBb16PWdAPQWsK-6RbU55TG-FKtQcp-fyN6S","A":"APP-4UM40760X5116022W"}
CO={"U":"colin_1269826654_biz_api1.anlanda.com","P":"1269826660","S":"Aaak5hACF1GPVs-uBDZOqo70Ds33AehZ.JgUSYH66QKHdcZ3HRicDvlP","A":"APP-80W284485P519543T"}
S="support@yanobeauty.com"; OUT={}
def log(*a): print(*a,flush=True)
def bal(url,c): return subprocess.run(["curl","-sS","-m","20",url,"-d","USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1"%(c["U"],c["P"],c["S"])],capture_output=True,text=True).stdout
def hdr(c): return ["-H","X-PAYPAL-SECURITY-USERID: "+c["U"],"-H","X-PAYPAL-SECURITY-PASSWORD: "+c["P"],"-H","X-PAYPAL-SECURITY-SIGNATURE: "+c["S"],"-H","X-PAYPAL-APPLICATION-ID: "+c["A"],"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
def call(c,u,e,t=30): return subprocess.run(["curl","-sS","-m",str(t),u]+hdr(c)+e,capture_output=True,text=True).stdout
def chainpay(ap,pd,c,tag,base):
    b=["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY_PRIMARY","--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://e.com/c","--data-urlencode","returnUrl=https://e.com/r",
       "--data-urlencode","receiverList.receiver(0).email="+S,"--data-urlencode","receiverList.receiver(0).amount=9.00","--data-urlencode","receiverList.receiver(0).primary=true",
       "--data-urlencode","receiverList.receiver(1).email="+base,"--data-urlencode","receiverList.receiver(1).amount=0.01"]
    r=call(c,ap,b); log("PAY",tag,r[:380].replace("\n"," ")); OUT["p_"+tag]=r
    m=re.search(r'"payKey":"([^"]+)"',r)
    if not m: return
    pk=m.group(1); log("KEY",tag,pk)
    for i in range(5):
        d=call(c,pd,["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],20); log("DET",tag,d[:350].replace("\n"," "))
        if "COMPLETED" in d: log("### COMPLETED",tag,pk); OUT["C_"+tag]=pk; break
        time.sleep(5)
log("BAL_MIEKA_LIVE",bal(GB,MI).replace("\n"," ")[:250]); 
log("BAL_MIEKA_SBX",bal(GBS,MI).replace("\n"," ")[:250])
log("BAL_COLIN_SBX",bal(GBS,CO).replace("\n"," ")[:250])
chainpay(APS,PDS,CO,"colin_sbx","mail@seeds.ca")
json.dump(OUT,open("q35169f_out.json","w"),indent=1); log("DONE")

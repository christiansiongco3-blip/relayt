import subprocess,re,time
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
PD="https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
U="mail_api1.seeds.ca"; P="SUABBYQHDK62TD6M"; S="AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o"; A="APP-0DG25441D42344257"
H=["-H","X-PAYPAL-SECURITY-USERID: "+U,"-H","X-PAYPAL-SECURITY-PASSWORD: "+P,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+S,"-H","X-PAYPAL-APPLICATION-ID: "+A,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
# fresh payKey
r=subprocess.run(["curl","-sS","-m","25",AP]+H+["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount=9.00"],capture_output=True,text=True).stdout
PK=re.search(r'"payKey":"([^"]+)"',r).group(1); print("PK",PK)
def st():
    d=subprocess.run(["curl","-sS","-m","20",PD]+H+["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+PK],capture_output=True,text=True).stdout
    m=re.search(r'"status":"([^"]+)"',d); return m.group(1) if m else "?"
def sh(args): return subprocess.run(args,capture_output=True,text=True).stdout
# login to get cookies
sh(["curl","-sS","-i","-m","30","-c","ck.txt","-A","Mozilla/5.0","-e","https://www.paypal.com/","-d","cmd=_login-submit&login_email="+U+"&login_password="+P+"&login.x=50&login.y=10","-o","/dev/null","https://www.paypal.com/cgi-bin/webscr"])
# inline approve attempts
for tag,data in [("ap+cred","cmd=_ap-payment&paykey=%s&login_email=%s&login_password=%s"%(PK,U,P)),
                 ("ap+agree","cmd=_ap-payment&paykey=%s&agree.x=1&agree.y=1"%(PK)),
                 ("flow_pay","cmd=_ap-payment&paykey=%s&action=PAY&feesPayer=EACHRECEIVER"%(PK))]:
    o=sh(["curl","-sS","-L","-m","30","-b","ck.txt","-c","ck.txt","-A","Mozilla/5.0","-o","-","-w","\nHTTP=%{http_code}","--data",data,"https://www.paypal.com/cgi-bin/webscr"])
    print("POST",tag,o[-120:].replace("\n"," "))
    time.sleep(3); print("  status",st())
# also webapps flow
for url in ["https://www.paypal.com/webapps/adaptivepayment/flow/pay?paykey="+PK,
            "https://www.paypal.com/webapps/adaptivepayment/flow/execute?paykey="+PK]:
    o=sh(["curl","-sS","-L","-m","25","-b","ck.txt","-A","Mozilla/5.0","-o","-","-w","\nHTTP=%{http_code}",url]); print("GET",url.split('/')[-1][:30],o[-80:].replace("\n"," "))
print("FINAL status",st())
print("BAL",subprocess.run(["curl","-sS","-m","15","https://api-3t.paypal.com/nvp","-d","USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1"%(U,P,S)],capture_output=True,text=True).stdout[-110:])
print("END")

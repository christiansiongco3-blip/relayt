import subprocess,re
def curl(url):
    return subprocess.run(["curl","-sS","-L","-m","30","-A","Mozilla/5.0",url],capture_output=True,text=True).stdout
h=curl("https://jewelenvy.ca")
print("LEN",len(h))
for kw in ['paypal','PayPal','application','adaptive','adaptivepayment','APP','braintree','client-id','merchant']:
    for m in re.finditer(re.escape(kw),h):
        seg=h[max(0,m.start()-60):m.start()+120].replace("\n"," ")
        print(kw,"::",seg[:180])
    print("---")
# all js/src urls
for u in set(re.findall(r'(?:src|href)="([^"]+)"',h)):
    if re.search(r'paypal|checkout|cart|payment',u,re.I): print("URL",u)

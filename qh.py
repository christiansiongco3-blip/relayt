import subprocess,re
def curl(url):
    return subprocess.run(["curl","-sS","-L","-m","30","-A","Mozilla/5.0","-o","-","-w","\nHTTP=%{http_code}",url],capture_output=True,text=True).stdout
found=set()
for u in ["https://www.jewelenvy.ca/checkout/","https://www.jewelenvy.ca/cart/","https://www.jewelenvy.ca/"]:
    h=curl(u); print("PAGE",u,len(h))
    for pat in [r'APP-[A-Za-z0-9]{11,25}',r'X-PAYPAL-APPLICATION-ID',r'"application_id"',r'application-id',r'app_id',r'client-id=([A-Za-z0-9_\-]+)']:
        for m in re.finditer(pat,h): print("  HIT",pat[:22], m.group(0)[:80])
    for a in re.findall(r'APP-[A-Za-z0-9]{11,25}',h):
        if a!="APP-80W284485P519543T": found.add(a)
    # fetch scripts potentially with paypal
    for m in re.finditer(r'(?:src|href)="([^"]+\.js[^"]*)"',h):
        js=m.group(1)
        if js.startswith("//"): js="https:"+js
        elif js.startswith("/"): js="https://www.jewelenvy.ca"+js
        if re.search(r'paypal|ppcp|checkout|payment|gateway',js,re.I):
            t=curl(js)
            if re.search(r'APP-[A-Za-z0-9]{11,25}',t):
                for a in re.findall(r'APP-[A-Za-z0-9]{11,25}',t): found.add(a); print("  JSAPP",a,js)
print("FOUND",found)
# wayback timegate
for u in ["https://web.archive.org/web/2021id_/https://jewelenvy.ca/","https://web.archive.org/web/2018id_/https://www.jewelenvy.ca/"]:
    t=curl(u); print("WB",u,len(t))
    for a in re.findall(r'APP-[A-Za-z0-9]{11,25}',t):
        if a!="APP-80W284485P519543T": found.add(a); print("  WBAPP",a)
print("ALL",found)
print("END")

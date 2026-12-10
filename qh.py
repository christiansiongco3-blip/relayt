import subprocess,re,json
B="https://www.jewelenvy.com"
def curl(url,extra=None):
    return subprocess.run(["curl","-sS","-L","-m","30","-A","Mozilla/5.0","-o","-","-w","\nHTTP=%{http_code}",url]+(extra or []),capture_output=True,text=True).stdout
h=curl(B)
print("len",len(h))
for kw in ['APP-','client-id','client_id','paypal','PayPal','shopify','woocommerce','sdk/js','braintree','ppcp']:
    m=re.search(re.escape(kw),h)
    if m: print(kw,"::",h[max(0,m.start()-50):m.start()+120].replace("\n"," ")[:200])
for a in re.findall(r'APP-[A-Za-z0-9]{11,25}',h): print("APP",a)
print("=== wp-json? ===")
j=curl(B+"/wp-json/")
print("json len",len(j),j[:80].replace("\n"," "))
if j.lstrip().startswith("{"):
    try:
        d=json.loads(j); print("ns",d.get("namespaces"))
    except: pass
# cart/checkout
for p in ["/cart/","/checkout/"]:
    r=curl(B+p); print(p,r[-20:].strip(),"len",len(r))
    for m in re.finditer(r'client-id["\']?\s*[:=]\s*["\']([A-Za-z0-9_\-]{20,})',r): print(" CID",m.group(1))
    for m in re.finditer(r'sdk/js\?[^"\']*',r): print(" SDK",m.group(0)[:180])
print("END")

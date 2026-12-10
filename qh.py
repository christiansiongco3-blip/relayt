import subprocess,re
B="https://www.jewelenvy.ca"
def curl(path):
    return subprocess.run(["curl","-sS","-L","-m","30","-A","Mozilla/5.0","-o","-","-w","\nHTTP=%{http_code}",B+path],capture_output=True,text=True).stdout
for p in ["/wc/v3/wc_paypal/common/merchant","/wc/v3/wc_paypal/common/seller-account","/wc/v3/wc_paypal/settings","/wc/v3/wc_paypal/features","/paypal/v1/shipping-callback","/cart/"]:
    r=curl(p); print("###",p,r[-40:].strip(),"len",len(r))
    for kw in ['client','secret','client_id','client-id','APP-','merchant','payer','Braintree','token']:
        for m in re.finditer(re.escape(kw),r,):
            s=r[max(0,m.start()-40):m.start()+90].replace("\n"," ")
            if len(s)>5: print("  ",kw,"::",s[:150])
            break
    print()
print("END")

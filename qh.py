import subprocess,re
B="https://www.jewelenvy.ca"
c=subprocess.run(["curl","-sS","-L","-m","30","-A","Mozilla/5.0",B+"/cart/"],capture_output=True,text=True).stdout
print("len",len(c))
for pat in [r'client-id=([A-Za-z0-9_\-]+)',r'client_id=([A-Za-z0-9_\-]+)',r'["\']client-id["\']\s*:\s*["\']([^"\']+)',r'["\']client_id["\']\s*:\s*["\']([^"\']+)',r'merchant-id=([A-Za-z0-9_\-]+)',r'data-client-token["\']?\s*[:=]\s*["\']([^"\']+)']:
    for m in re.finditer(pat,c): print("HIT",pat,"->",m.group(1)[:80])
for m in re.finditer(r'sdk/js[^"\']*', c): print("SDKJS",m.group(0)[:200])
# look at the sdk boot config for a client id near 'components'
i=c.find('wc_ppcp_sdk_v6')
print(c[i:i+1200])

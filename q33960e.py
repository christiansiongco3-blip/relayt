import json, re, subprocess, time
PD = "https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
U = "mail_api1.seeds.ca"
P = "KLE23JWS47UW8B5W"
S = "AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o"
A = "APP-0DG25441D42344257"
KEYS = ["AP-1N487299938690902", "AP-79M1182256252102H"]

def log(*a):
    print(*a, flush=True)

def detail(pk):
    return subprocess.run(["curl", "-sS", "-m", "20", PD,
                        "-H", "X-PAYPAL-SECURITY-USERID: " + U, "-H", "X-PAYPAL-SECURITY-PASSWORD: " + P,
                        "-H", "X-PAYPAL-SECURITY-SIGNATURE: " + S, "-H", "X-PAYPAL-APPLICATION-ID: " + A,
                        "-H", "X-PAYPAL-REQUEST-DATA-FORMAT: NV", "-H", "X-PAYPAL-RESPONSE-DATA-FORMAT: JSON",
                        "--data-urlencode", "requestEnvelope.errorLanguage=en_US",
                        "--data-urlencode", "payKey=" + pk], capture_output=True, text=True).stdout

for rnd in range(6):
    for pk in KEYS:
        d = detail(pk)
        st = ""
        try:
            st = json.loads(d).get("status", "")
        except Exception:
            pass
        log("R", rnd, pk, "status", st, d[:700].replace("\n", " "))
    if any('"status":"COMPLETED"' in detail(pk) for pk in KEYS):
        log("SOME COMPLETED")
        break
    time.sleep(50)
print("DONE")
for pk in KEYS:
    r = subprocess.run(["curl","-sSL","-m","25","-A","Mozilla/5.0","https://www.paypal.com/webapps/adaptivepayment/flow/pay?paykey="+pk],capture_output=True,text=True).stdout
    log("PAGE",pk,len(r),"login" in r.lower(),"approve" in r.lower(),"complete" in r.lower())
    open("page_"+pk+".html","w").write(r)
print("DONE2")

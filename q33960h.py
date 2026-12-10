import json, re, subprocess, time
AP = "https://svcs.paypal.com/AdaptivePayments/Pay"
EX = "https://svcs.paypal.com/AdaptivePayments/ExecutePayment"
PD = "https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
U = "mail_api1.seeds.ca"
P = "SUABBYQHDK62TD6M"
S = "AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o"
A = "APP-0DG25441D42344257"
RECIP = "support@yanobeauty.com"
H = ["-H", "X-PAYPAL-SECURITY-USERID: " + U, "-H", "X-PAYPAL-SECURITY-PASSWORD: " + P,
     "-H", "X-PAYPAL-SECURITY-SIGNATURE: " + S, "-H", "X-PAYPAL-APPLICATION-ID: " + A,
     "-H", "X-PAYPAL-REQUEST-DATA-FORMAT: NV", "-H", "X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]

def log(*a):
    print(*a, flush=True)

def pay(action="PAY", amt="9.00"):
    body = ["--data-urlencode", "requestEnvelope.errorLanguage=en_US", "--data-urlencode", "actionType=" + action,
            "--data-urlencode", "currencyCode=USD", "--data-urlencode", "feesPayer=EACHRECEIVER",
            "--data-urlencode", "cancelUrl=https://example.com/c", "--data-urlencode", "returnUrl=https://example.com/r",
            "--data-urlencode", "receiverList.receiver(0).email=" + RECIP,
            "--data-urlencode", "receiverList.receiver(0).amount=" + amt]
    return subprocess.run(["curl", "-sS", "-m", "25", AP] + H + body, capture_output=True, text=True).stdout

def execute(pk):
    return subprocess.run(["curl", "-sS", "-m", "25", EX] + H +
        ["--data-urlencode", "requestEnvelope.errorLanguage=en_US", "--data-urlencode", "payKey=" + pk],
        capture_output=True, text=True).stdout

def detail(pk):
    return subprocess.run(["curl", "-sS", "-m", "20", PD] + H +
        ["--data-urlencode", "requestEnvelope.errorLanguage=en_US", "--data-urlencode", "payKey=" + pk],
        capture_output=True, text=True).stdout

# 1) try ExecutePayment on an existing CREATED implicit payKey
for pk in ["AP-5EX56685JA165434P", "AP-1N487299938690902"]:
    r = execute(pk)
    log("EXEC", pk, r[:300].replace("\n", " "))
    d = detail(pk)
    try:
        log("  status", json.loads(d).get("status"))
    except Exception:
        log("  detail", d[:160])

# 2) CREATE then ExecutePayment
pr = pay("CREATE")
log("CREATE", pr[:300].replace("\n", " "))
m = re.search(r'"payKey":"([^"]+)"', pr)
if m:
    pk = m.group(1)
    r = execute(pk)
    log("EXEC2", pk, r[:300].replace("\n", " "))
    for i in range(5):
        time.sleep(8)
        d = detail(pk)
        try:
            log("D", i, json.loads(d).get("status"))
        except Exception:
            pass

# 3) approval page text
for pk in ["AP-5EX56685JA165434P"]:
    r = subprocess.run(["curl","-sSL","-m","25","-A","Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1","https://www.paypal.com/webapps/adaptivepayment/flow/pay?paykey="+pk],capture_output=True,text=True).stdout
    txt = re.sub(r'<script.*?</script>', ' ', r, flags=re.S)
    txt = re.sub(r'<style.*?</style>', ' ', txt, flags=re.S)
    txt = re.sub(r'<[^>]+>', ' ', txt)
    txt = re.sub(r'\s+', ' ', txt)
    log("PAGE", len(r), txt[:700])
print("DONE")

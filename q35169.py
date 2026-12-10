import os, json, re, subprocess, time

GB = "https://api-3t.paypal.com/nvp"
GBS = "https://api-3t.sandbox.paypal.com/nvp"
AP = "https://svcs.paypal.com/AdaptivePayments/Pay"
PD = "https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
EP = "https://svcs.paypal.com/AdaptivePayments/ExecutePayment"
R = "support@yanobeauty.com"
OUT = {}
SE = {"U": "mail_api1.seeds.ca", "P": "SUABBYQHDK62TD6M",
      "S": "AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o",
      "A": "APP-0DG25441D42344257"}
CO = {"U": "colin_1269826654_biz_api1.anlanda.com", "P": "1269826660",
      "S": "Aaak5hACF1GPVs-uBDZOqo70Ds33AehZ.JgUSYH66QKHdcZ3HRicDvlP"}
OLDKEY = "AP-79M1182256252102H"

def log(*a): print(*a, flush=True)

def bal(url, c):
    return subprocess.run(["curl", "-sS", "-m", "20", url, "-d",
        "USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1" % (c["U"], c["P"], c["S"])],
        capture_output=True, text=True).stdout

def adapHdr(c, a):
    return ["-H", "X-PAYPAL-SECURITY-USERID: " + c["U"], "-H", "X-PAYPAL-SECURITY-PASSWORD: " + c["P"],
            "-H", "X-PAYPAL-SECURITY-SIGNATURE: " + c["S"], "-H", "X-PAYPAL-APPLICATION-ID: " + a,
            "-H", "X-PAYPAL-REQUEST-DATA-FORMAT: NV", "-H", "X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]

def pay(action, a, amt="9.00"):
    body = ["--data-urlencode", "requestEnvelope.errorLanguage=en_US",
            "--data-urlencode", "actionType=" + action,
            "--data-urlencode", "currencyCode=USD",
            "--data-urlencode", "feesPayer=EACHRECEIVER",
            "--data-urlencode", "cancelUrl=https://example.com/c",
            "--data-urlencode", "returnUrl=https://example.com/r",
            "--data-urlencode", "receiverList.receiver(0).email=" + R,
            "--data-urlencode", "receiverList.receiver(0).amount=" + amt]
    return subprocess.run(["curl", "-sS", "-m", "30", AP] + adapHdr(SE, a) + body,
                          capture_output=True, text=True).stdout

def details(a, pk):
    return subprocess.run(["curl", "-sS", "-m", "20", PD] + adapHdr(SE, a) +
        ["--data-urlencode", "requestEnvelope.errorLanguage=en_US",
         "--data-urlencode", "payKey=" + pk], capture_output=True, text=True).stdout

def execpay(a, pk):
    return subprocess.run(["curl", "-sS", "-m", "25", EP] + adapHdr(SE, a) +
        ["--data-urlencode", "requestEnvelope.errorLanguage=en_US",
         "--data-urlencode", "payKey=" + pk], capture_output=True, text=True).stdout

def poll(a, pk, tag, n=6, gap=6):
    for i in range(n):
        d = details(a, pk)
        log("DETAIL", tag, d[:400].replace("\n", " "))
        if "COMPLETED" in d:
            log("### COMPLETED", tag, pk, d[:400]); return True
        time.sleep(gap)
    return False

log("== STEP1 balance seeds ==")
b = bal(GB, SE); log("BAL_SEEDS", b.replace("\n", " ")[:300]); OUT["bal_seeds"] = b

log("== STEP2 repoll old payKey with correct creds ==")
d = details(SE["A"], OLDKEY); log("OLDDETAIL", d[:400].replace("\n", " ")); OUT["olddetail"] = d
m = re.search(r'"status":"([^"]+)"', d); log("OLDSTATUS", m.group(1) if m else "?")
log("APPROVALURL", "https://www.paypal.com/webapps/adaptivepayment/flow/pay?paykey=" + OLDKEY)

for ACT in ("PAY_PRIMARY", "PAY"):
    log("== PAY actionType=%s ==" % ACT)
    r = pay(ACT, SE["A"]); log("PAYRESP", ACT, r[:500].replace("\n", " ")); OUT["pay_" + ACT] = r
    mm = re.search(r'"payKey":"([^"]+)"', r)
    if mm:
        pk = mm.group(1); log("***PAYKEY", ACT, pk)
        er = execpay(SE["A"], pk); log("EXEC", ACT, pk, er[:400].replace("\n", " ")); OUT["exec_" + ACT] = er
        if poll(SE["A"], pk, ACT + ":" + pk):
            OUT["COMPLETED"] = pk; break
    else:
        log("NOPAYKEY", ACT, r[:300])

log("== STEP6 colin GetBalance live ==")
cb = bal(GB, CO); log("BAL_COLIN_LIVE", cb.replace("\n", " ")[:300]); OUT["bal_colin_live"] = cb
log("== STEP6b colin GetBalance sandbox ==")
cbs = bal(GBS, CO); log("BAL_COLIN_SBX", cbs.replace("\n", " ")[:300]); OUT["bal_colin_sbx"] = cbs

json.dump(OUT, open("q35169_out.json", "w"), indent=1)
log("DONE")

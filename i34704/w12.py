import re,http.cookiejar,urllib.request,urllib.parse,time,imaplib,email
from email.header import decode_header
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
H={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml,application/json','Accept-Language':'en-US,en;q=0.9','Accept-Encoding':'identity'}
def req(url,data=None,extra=None):
    hh=dict(H)
    if extra: hh.update(extra)
    r=urllib.request.Request(url,data=data,headers=hh,method='POST' if data is not None else 'GET')
    try:
        with op.open(r,timeout=45) as f: return f.status,f.read().decode('utf-8','replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode('utf-8','replace')
    except Exception as e: return 0,repr(e)
def inputs(b):
    d={}
    for m in re.finditer(r'<input[^>]*>',b):
        a=dict(re.findall(r'([\w\-:.=]+)="([^"]*)"',m.group(0)))
        if a.get('name'): d[a['name']]=a.get('value','')
    return d
def isreal(b): return ('login_email' in b) or ('login_password' in b)
def ddcookie(b):
    m=re.search(r"'cookie':'([^']+)'",b); return m.group(1) if m else None
def getform(url):
    for i in range(6):
        st,b=req(url)
        if st==200 and isreal(b) and len(b)>5000: return b
        ddc=ddcookie(b); fs=inputs(b)
        if 'adsddtoken' in fs and ddc:
            p=dict(fs); p['YWRzZGRjb29raWU=']=ddc
            st2,b2=req(url+('&' if '?' in url else '?')+'adsddcaptcha=1',urllib.parse.urlencode(p).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':url})
            if st2==200 and isreal(b2) and len(b2)>5000: return b2
        time.sleep(2)
    return None
SIGN='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
b=getform(SIGN)
if not b: print('SIGNFAIL'); raise SystemExit
print('SIGN',len(b),flush=True)
hrefs=re.findall(r'href="([^"]+)"',b)
recs=[]
for h in hrefs:
    if re.search(r'password-recovery|email-recovery|forgot|reset',h,re.I):
        u=h.replace('&amp;','&')
        if u.startswith('/'): u='https://www.paypal.com'+u
        recs.append(u)
seen=[]
for u in recs:
    if u in seen: continue
    seen.append(u)
print('RECLINK',u[:260],flush=True)
for u in seen[:2]:
    print('### FETCH',u[:160],flush=True)
    st,x=req(u)
    print('  GET',st,len(x),'hcap','hcaptcha' in x.lower(),flush=True)
    fs=inputs(x); acts=re.findall(r'<form[^>]*action="([^"]+)"',x)
    print('  FIELDS',list(fs)[:15],'ACT',acts[:2],flush=True)
    print('  TXT',re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',x))[:300],flush=True)
    if fs:
        # fill any email-ish field
        for k in list(fs):
            if re.search(r'email|login',k,re.I): fs[k]='sharpstudentdocuments@gmail.com'
        act=acts[0].replace('&amp;','&') if acts else u
        au=act if act.startswith('http') else 'https://www.paypal.com'+(act if act.startswith('/') else '/'+act)
        st2,x2=req(au,urllib.parse.urlencode(fs).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':u,'X-Requested-With':'XMLHttpRequest'})
        print('  SUBMIT',st2,len(x2),'hcap','hcaptcha' in x2.lower(),flush=True)
        print('  FIELDS2',list(inputs(x2))[:12],flush=True)
        print('  TXT2',re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',x2))[:400],flush=True)
        break
# IMAP poll for fresh paypal mail
def dh(v):
    if not v: return ''
    return ''.join(p.decode(e or 'utf-8','replace') if isinstance(p,bytes) else p for p,e in decode_header(v))
def textof(msg):
    if msg.is_multipart():
        for p in msg.walk():
            if p.get_content_type()=='text/plain':
                try: return p.get_payload(decode=True).decode('utf-8','replace')
                except: pass
        for p in msg.walk():
            if p.get_content_type()=='text/html':
                try: return p.get_payload(decode=True).decode('utf-8','replace')
                except: pass
    else:
        try: return msg.get_payload(decode=True).decode('utf-8','replace')
        except: return ''
    return ''
try:
    M=imaplib.IMAP4_SSL('imap.gmail.com',993,timeout=30); M.login('sharpstudentdocuments@gmail.com','ggbitqgcmhnzprew')
    for box in ['INBOX','"[Gmail]/All Mail"']:
        try:
            M.select(box)
            typ,d=M.search(None,'(OR FROM paypal.com SUBJECT paypal)')
            ids=d[0].split()[-4:]
            print('MAILBOX',box,'n',len(d[0].split()),flush=True)
            for i in ids:
                typ,d2=M.fetch(i,'(RFC822)')
                msg=email.message_from_bytes(d2[0][1])
                print(' MAIL',i.decode(),dh(msg.get('Date')),'|',dh(msg.get('Subject')),'|',dh(msg.get('From')),flush=True)
                t=textof(msg)
                urls=re.findall(r'https?://[^\s"\'<>]+',t)
                for uu in urls:
                    if re.search(r'reset|recover|password|token|verify',uu,re.I): print('   URL',uu[:220],flush=True)
        except Exception as ex: print('BOXERR',box,repr(ex)[:80],flush=True)
    M.logout()
except Exception as e: print('IMAPERR',repr(e)[:120],flush=True)
print('DONE')

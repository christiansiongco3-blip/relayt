import re,http.cookiejar,urllib.request,urllib.parse,time,imaplib,email
from email.header import decode_header
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
Hbase={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml,application/json','Accept-Language':'en-US,en;q=0.9','Accept-Encoding':'identity'}
def newsess():
    cj=http.cookiejar.CookieJar(); return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def req(op,url,data=None,extra=None):
    hh=dict(Hbase)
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
def getrec(op):
    SIGN='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
    st,b=req(op,SIGN)
    if not (st==200 and 'login_email' in b): return None,None
    for h in re.findall(r'href="([^"]+)"',b):
        if 'password-recovery' in h:
            u=h.replace('&amp;','&')
            if u.startswith('/'): u='https://www.paypal.com'+u
            return u,b
    return None,b
def txt(b): return re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',b))
CANDS=['sharpstudentdocuments@gmail.com','examsguide3@gmail.com','themanpappylove@gmail.com']
for email in CANDS:
    op=newsess()
    u,sign=getrec(op)
    print('#####',email,'rec',bool(u),flush=True)
    if not u: continue
    st,b=req(op,u)
    print(' PWRPAGE',st,len(b),'hcap','hcaptcha' in b.lower(),flush=True)
    fs=inputs(b); acts=re.findall(r'<form[^>]*action="([^"]+)"',b)
    print('  FIELDS',list(fs)[:15],'ACT',acts[:2],flush=True)
    # pick email field
    ef=None
    for k in fs:
        if k in ('email1','email','login_email','emailId'): ef=k
    if not ef:
        for k in fs:
            if re.search(r'email',k,re.I): ef=k; break
    print('  EMAILFIELD',ef,'TXT',txt(b)[:260],flush=True)
    if not ef: 
        continue
    fs[ef]=email
    act=acts[0].replace('&amp;','&') if acts else u
    au=act if act.startswith('http') else 'https://www.paypal.com'+(act if act.startswith('/') else '/'+act)
    st2,x2=req(op,au,urllib.parse.urlencode(fs).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':u,'X-Requested-With':'XMLHttpRequest'})
    print('  SUBMIT',st2,len(x2),'hcap','hcaptcha' in x2.lower(),flush=True)
    print('  FIELDS2',list(inputs(x2))[:14],flush=True)
    print('  TXT2',txt(x2)[:420],flush=True)
# IMAP fresh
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
    M.select('"[Gmail]/All Mail"')
    typ,d=M.search(None,'(FROM "paypal.com")')
    ids=d[0].split()[-6:]
    print('PAYPAL_MAILS',len(d[0].split()),flush=True)
    for i in ids:
        typ,d2=M.fetch(i,'(RFC822)')
        msg=email.message_from_bytes(d2[0][1])
        print(' MAIL',i.decode(),dh(msg.get('Date')),'|',dh(msg.get('Subject'))[:80],'|',dh(msg.get('From'))[:50],flush=True)
        t=textof(msg)
        for uu in re.findall(r'https?://[^\s"\'<>]+',t):
            if re.search(r'reset|recover|password|token|verify|link',uu,re.I): print('   URL',uu[:230],flush=True)
    M.logout()
except Exception as e: print('IMAPERR',repr(e)[:120],flush=True)
print('DONE')

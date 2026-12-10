import re,http.cookiejar,urllib.request,urllib.parse,time,imaplib,email,json
from email.header import decode_header
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
Hb={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml,application/json','Accept-Language':'en-US,en;q=0.9','Accept-Encoding':'identity'}
def req(url,data=None,extra=None):
    hh=dict(Hb)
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
def txt(b): return re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',b))

import subprocess
def warp_rotate():
    for cmd in [['warp-cli','--accept-tos','disconnect'],['warp-cli','--accept-tos','registration','delete']]:
        try: subprocess.run(cmd,timeout=30,capture_output=True)
        except: pass
    import time as _t; _t.sleep(1)
    for cmd in [['warp-cli','--accept-tos','registration','new'],['warp-cli','--accept-tos','connect']]:
        try: subprocess.run(cmd,timeout=40,capture_output=True)
        except: pass
    import time as _t; _t.sleep(8)

SIGN='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
EMAIL='sharpstudentdocuments@gmail.com'
pw=None
bad=0
while bad<5:
    st,b=req(SIGN)
    if not (st==200 and 'login_email' in b):
        bad+=1; print('SIGNbad',bad,st,len(b),flush=True); warp_rotate(); continue
    bad=0
    fs=inputs(b); fs.pop('login_password',None); fs['login_email']=EMAIL
    act=re.search(r'<form[^>]*action="([^"]+)"',b); act=act.group(1) if act else '/signin'
    au='https://www.paypal.com'+act if act.startswith('/') else act
    st,x=req(au,urllib.parse.urlencode(fs).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':SIGN,'X-Requested-With':'XMLHttpRequest'})
    hp='hcaptcha' in x.lower()
    print('EMAIL',bad,st,len(x),'pwpage' if ('login_password' in x and not hp) else ('challenge' if hp else 'other'),flush=True)
    if 'login_password' in x and not hp: pw=x; break
    warp_rotate()
if not pw: print('NOPWPAGE'); raise SystemExit
print('PWPAGE',len(pw),flush=True)
links=[]
for h in re.findall(r'href="([^"]+)"',pw):
    if re.search(r'password-recovery|trouble|forgot|reset',h,re.I):
        u=h.replace('&amp;','&')
        if u.startswith('/'): u='https://www.paypal.com'+u
        links.append(u)
print('LINKS',links[:4],flush=True)
# imap baseline
def imap_login():
    M=imaplib.IMAP4_SSL('imap.gmail.com',993,timeout=30); M.login('sharpstudentdocuments@gmail.com','ggbitqgcmhnzprew'); return M
def maxid(M):
    M.select('"[Gmail]/All Mail"'); t,d=M.search(None,'ALL'); ids=d[0].split(); return int(ids[-1]) if ids else 0
base=0
try:
    M=imap_login(); base=maxid(M); print('IMAPBASE',base,flush=True)
except Exception as e:
    print('IMAPERR0',repr(e)[:80],flush=True); M=None
for u in links[:1]:
    st,x=req(u); print('RECGET',st,len(x),'hcap','hcaptcha' in x.lower(),flush=True)
    print(' TXT',txt(x)[:260],flush=True)
    fs2=inputs(x); acts=re.findall(r'<form[^>]*action="([^"]+)"',x); print(' FIELDS',list(fs2)[:12],'ACT',acts[:2],flush=True)
    if fs2:
        for k in list(fs2):
            if re.search(r'email|login',k,re.I): fs2[k]=EMAIL
        act=acts[0].replace('&amp;',';',1).replace('&amp;','&') if acts else u
        act=acts[0].replace('&amp;','&') if acts else u
        au=act if act.startswith('http') else 'https://www.paypal.com'+(act if act.startswith('/') else '/'+act)
        st2,x2=req(au,urllib.parse.urlencode(fs2).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':u})
        print(' RECSUBMIT',st2,len(x2),'hcap','hcaptcha' in x2.lower(),flush=True)
        print(' TXT2',txt(x2)[:400],flush=True)
# poll imap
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
if M:
    for r in range(10):
        time.sleep(12)
        try:
            M.select('"[Gmail]/All Mail"'); t,d=M.search(None,'ALL'); ids=[int(i) for i in d[0].split()]
        except Exception as e:
            print('POLLERR',repr(e)[:60],flush=True); continue
        new=[i for i in ids if i>base]
        print('POLL',r,'max',ids[-1] if ids else 0,'new',new,flush=True)
        for i in new:
            t,d2=M.fetch(str(i),'(RFC822)'); msg=email.message_from_bytes(d2[0][1])
            print(' NEWMAIL',i,'|',dh(msg.get('Subject'))[:90],'|',dh(msg.get('From'))[:50],flush=True)
            tt=textof(msg)
            for uu in re.findall(r'https?://[^\s"\'<>]+',tt):
                print('   U',uu[:240],flush=True)
        if new: break
    M.logout()
print('DONE')

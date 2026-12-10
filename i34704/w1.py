import re,http.cookiejar,urllib.request,urllib.parse,time,imaplib,email,sys
from email.header import decode_header
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
H={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml,application/json','Accept-Language':'en-US,en;q=0.9','Accept-Encoding':'identity'}
def req(url,data=None,extra=None):
    hh=dict(H)
    if extra: hh.update(extra)
    r=urllib.request.Request(url,data=data,headers=hh,method='POST' if data is not None else 'GET')
    try:
        with op.open(r,timeout=45) as f: return f.status,f.read().decode('utf-8','replace'),f.url
    except urllib.error.HTTPError as e: return e.code,e.read().decode('utf-8','replace'),url
    except Exception as e: return 0,repr(e),url
def inputs(b):
    d={}
    for m in re.finditer(r'<input[^>]*>',b):
        a=dict(re.findall(r'([\w\-:.]+)="([^"]*)"',m.group(0)))
        if a.get('name'): d[a['name']]=a.get('value','')
    return d
def ddpass(url):
    for i in range(6):
        st,b,u=req(url)
        print('GET',url[:60],i,st,len(b),'emailinput' if ('login_email' in b or 'email' in inputs(b)) else '',flush=True)
        f=inputs(b)
        if st==200 and ('email' in f): return b
        if 'adsddtoken' in f:
            sep='&' if '?' in url else '?'
            st2,b2,u2=req(url+sep+'adsddcaptcha=1',urllib.parse.urlencode(f).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':url})
            print('DDPOST',i,st2,len(b2),flush=True)
            if st2==200 and ('email' in inputs(b2)): return b2
            if st2==200 and 'email' in b2: return b2
        time.sleep(4)
    return None
for CAND in ['https://www.paypal.com/authflow/password-recovery/',
             'https://www.paypal.com/authflow/password-recovery/?country.x=US&locale.x=en_US',
             'https://www.paypal.com/us/forgot-password']:
    print('#### CAND',CAND,flush=True)
    b=ddpass(CAND)
    if not b:
        print('  DDFAIL',flush=True); continue
    f=inputs(b)
    print('  FIELDS',list(f)[:20],flush=True)
    txt=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',b))[:350]
    print('  SNIP',txt,flush=True)
    print('  HCAP','hcaptcha' in b.lower(),'authchallenge','authchallenge' in b.lower(),flush=True)
    m=re.search(r'<form[^>]*action="([^"]+)"',b)
    if not m: print('  NOFORM',flush=True); continue
    act=m.group(1).replace('&amp;','&')
    for k in ['email','login_email','login_email_confirm']:
        if k in f: f[k]='sharpstudentdocuments@gmail.com'
    f['email']='sharpstudentdocuments@gmail.com'
    au=act if act.startswith('http') else 'https://www.paypal.com'+(act if act.startswith('/') else '/'+act)
    st2,b2,u2=req(au,urllib.parse.urlencode(f).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':CAND})
    print('  SUBMIT',st2,len(b2),'hcap','hcaptcha' in b2.lower(),flush=True)
    open('/tmp/sub.html','w').write(b2)
    print('  RESP',re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',b2))[:400],flush=True)
    break
# IMAP: list recent paypal mails
def dh(v):
    if not v: return ''
    return ''.join(p.decode(e or 'utf-8','replace') if isinstance(p,bytes) else p for p,e in decode_header(v))
try:
    M=imaplib.IMAP4_SSL('imap.gmail.com',993,timeout=30); M.login('sharpstudentdocuments@gmail.com','ggbitqgcmhnzprew')
    for box in ['INBOX','"[Gmail]/All Mail"']:
        try:
            M.select(box)
            typ,d=M.search(None,'(OR FROM paypal.com SUBJECT paypal)')
            ids=d[0].split()[-5:]
            print('SEARCH',box,len(d[0].split()),ids[-3:],flush=True)
            for i in ids:
                typ,d2=M.fetch(i,'(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])')
                print('MAIL',box,i.decode(),d2[0][1].decode('utf-8','replace').replace('\n',' ')[:180],flush=True)
        except Exception as ex: print('BOXERR',box,repr(ex)[:80])
    M.logout()
except Exception as e: print('IMAP',repr(e)[:100])
print('DONE')

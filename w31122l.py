import re,http.cookiejar,urllib.request,urllib.parse,json,sys
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
cj=http.cookiejar.CookieJar()
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def dd_session():
    ua=UA
    hdr={'User-Agent':ua,'Accept':'text/html,application/xhtml+xml','Accept-Language':'en-US,en;q=0.9'}
    url='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
    try:
        req=urllib.request.Request(url,headers=hdr)
        with op.open(req,timeout=40) as f: body=f.read(); st=f.status
    except urllib.error.HTTPError as e: st=e.code; body=e.read()
    except Exception as e: print('DDGETEXC',repr(e)[:80]); return None
    txt=body.decode(errors='replace')
    print('DDGET',st,len(body),'login_email' in txt,flush=True)
    if st==200 and 'login_email' in txt: return txt
    fields={}
    for m in re.finditer(r'<input[^>]*name="([^"]+)"[^>]*value="([^"]*)"',txt): fields[m.group(1)]=m.group(2)
    for m in re.finditer(r'<input[^>]*value="([^"]*)"[^>]*name="([^"]+)"',txt): fields.setdefault(m.group(2),m.group(1))
    if not fields: print('NOFIELDS'); return None
    data=urllib.parse.urlencode(fields).encode()
    hdr2=dict(hdr); hdr2['Content-Type']='application/x-www-form-urlencoded'; hdr2['Referer']=url
    try:
        req=urllib.request.Request('https://www.paypal.com/signin?adsddcaptcha=1',data=data,headers=hdr2,method='POST')
        with op.open(req,timeout=40) as f: body=f.read(); st=f.status
    except urllib.error.HTTPError as e: st=e.code; body=e.read()
    txt=body.decode(errors='replace')
    print('DDPOST',st,len(body),'login_email' in txt,flush=True)
    return txt if (st==200 and 'login_email' in txt) else None
lb=dd_session()
if not lb: print('DD_FAIL'); sys.exit()
act=re.search(r'<form[^>]*action="([^"]+)"',lb); act=act.group(1) if act else '/signin'
f={}
for m in re.finditer(r'<input[^>]*name="([^"]+)"[^>]*value="([^"]*)"',lb): f[m.group(1)]=m.group(2)
EMAIL='sharpstudentdocuments@gmail.com'
f['login_email']=EMAIL
h={'User-Agent':UA,'Accept':'text/html','Content-Type':'application/x-www-form-urlencoded','Referer':'https://www.paypal.com/signin'}
r=urllib.request.Request('https://www.paypal.com'+act if act.startswith('/') else act,data=urllib.parse.urlencode(f).encode(),headers=h,method='POST')
try:
    with op.open(r,timeout=40) as x: st=x.status; b2=x.read().decode('utf-8','replace')
except urllib.error.HTTPError as e: st=e.code; b2=e.read().decode('utf-8','replace')
low=b2.lower()
print('EMAILSTEP',st,len(b2),'PW' if 'login_password' in b2 else 'nameonly','HCAP' if 'hcaptcha' in low else '')
print('SNIP',re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',b2))[:250])
open('step2.html','w').write(b2)
print('DONE')

# attempt 2

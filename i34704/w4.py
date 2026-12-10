import re,http.cookiejar,urllib.request,urllib.parse,time
from http.cookies import SimpleCookie
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
H={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml','Accept-Language':'en-US,en;q=0.9','Accept-Encoding':'identity'}
def req(url,data=None,extra=None):
    hh=dict(H)
    if extra: hh.update(extra)
    r=urllib.request.Request(url,data=data,headers=hh,method='POST' if data is not None else 'GET')
    try:
        with op.open(r,timeout=45) as f: return f.status,f.read().decode('utf-8','replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode('utf-8','replace')
    except Exception as e: return 0,repr(e)
SIGN='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
good=False
for i in range(6):
    st,b=req(SIGN)
    print('GET',i,st,len(b),'login_email' in b,flush=True)
    if st==200 and 'login_email' in b: break
    m=re.search(r"'cookie':'([^']+)'",b)
    ddc=m.group(1) if m else None
    fs={}
    for mm in re.finditer(r'<input[^>]*>',b):
        a=dict(re.findall(r'([\w\-:.=]+)="([^"]*)"',mm.group(0)))
        if a.get('name'): fs[a['name']]=a.get('value','')
    act=re.search(r'<form[^>]*action="([^"]+)"',b)
    act=act.group(1).replace('&amp;','&') if act else SIGN
    au='https://www.paypal.com'+act if act.startswith('/') else act
    print(' dd',bool(ddc),'fields',list(fs),'act',act[:60],flush=True)
    if ddc:
        pg=urllib.parse.urlparse(SIGN); cj.set_cookie(http.cookiejar.Cookie(0,'datadome',ddc,None,False,pg.hostname,True,False,'/',True,False,None,False,None,None,{}))
        st2,b2=req(SIGN); print(' COOKIEGET',st2,len(b2),'login_email' in b2,flush=True)
        if st2==200 and 'login_email' in b2: good=True; break
        # also post with cookie field
        f2=dict(fs); f2['YWRzZGRjb29raWU=']=ddc
        st3,b3=req(au,urllib.parse.urlencode(f2).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':SIGN})
        print(' POSTCOOKIE',st3,len(b3),'login_email' in b3,flush=True)
        if st3==200 and 'login_email' in b3: b=b3; good=True; break
        st4,b4=req(SIGN+'&adsddcaptcha=1',urllib.parse.urlencode(f2).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':SIGN})
        print(' POST2',st4,len(b4),'login_email' in b4,flush=True)
        if st4==200 and 'login_email' in b4: b=b4; good=True; break
        print(' ERRSNIP',re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',b3))[:160],flush=True)
    time.sleep(3)
print('GOOD',good,flush=True)
if good:
    print('EMAILSTEP start',flush=True)
    act=re.search(r'<form[^>]*action="([^"]+)"',b); act=act.group(1) if act else '/signin'
    fs={}
    for mm in re.finditer(r'<input[^>]*>',b):
        a=dict(re.findall(r'([\w\-:.=]+)="([^"]*)"',mm.group(0)))
        if a.get('name'): fs[a['name']]=a.get('value','')
    fs['login_email']='sharpstudentdocuments@gmail.com'; fs.pop('login_password',None)
    au='https://www.paypal.com'+act if act.startswith('/') else act
    st,x=req(au,urllib.parse.urlencode(fs).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':SIGN,'X-Requested-With':'XMLHttpRequest'})
    print('EMAIL',st,len(x),'PW' if 'login_password' in x else '','HCAP' if 'hcaptcha' in x.lower() else '',flush=True)
    print('SNIP',re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',x))[:200],flush=True)
print('DONE')

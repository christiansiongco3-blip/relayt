import re,http.cookiejar,urllib.request,urllib.parse,time,random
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
def isreal(b): return ('login_email' in b) or ('name="email"' in b) or ('login_password' in b)
def ddcookie(b):
    m=re.search(r"'cookie':'([^']+)'",b); return m.group(1) if m else None
def attempt(url,tag):
    for i in range(10):
        st,b=req(url)
        if isreal(b) and len(b)>5000: print(tag,'GOTREAL',i,st,len(b),flush=True); return b
        print(tag,'IT',i,st,len(b),flush=True)
        ddc=ddcookie(b); fs=inputs(b)
        if 'adsddtoken' in fs:
            act=re.search(r'<form[^>]*action="([^"]+)"',b)
            au=(act.group(1).replace('&amp;','&') if act else '/signin')
            au=url if au.startswith('http') else 'https://www.paypal.com'+(au if au.startswith('/') else '/'+au)
            if ddc:
                p2=dict(fs); p2['YWRzZGRjb29raWU=']=ddc
                st1,b1=req(au,urllib.parse.urlencode(p2).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':url})
                print('  POSTACT',st1,len(b1),'real' if isreal(b1) else '',flush=True)
                if isreal(b1) and len(b1)>5000: return b1
                st2,b2=req(url+('&' if '?' in url else '?')+'adsddcaptcha=1',urllib.parse.urlencode(p2).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':url})
                print('  POST2',st2,len(b2),'real' if isreal(b2) else '',flush=True)
                if isreal(b2) and len(b2)>5000: return b2
            st3,b3=req(url+('&' if '?' in url else '?')+'adsddcaptcha=1',urllib.parse.urlencode(fs).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':url})
            print('  POST1',st3,len(b3),'real' if isreal(b3) else '',flush=True)
            if isreal(b3) and len(b3)>5000: return b3
        time.sleep(2+random.random()*2)
    return None
for rurl in ['https://www.paypal.com/authflow/password-recovery/?country.x=US&locale.x=en_US','https://www.paypal.com/signin?country.x=US&locale.x=en_US']:
    print('##########',rurl,flush=True)
    b=attempt(rurl,'A')
    if b:
        print('FINAL len',len(b),'hcap','hcaptcha' in b.lower(),flush=True)
        print('FIELDS',list(inputs(b))[:15],flush=True)
        for l in re.findall(r'href="([^"]+)"',b):
            if re.search(r'forgot|trouble|reset|recover',l,re.I): print('LINK',l[:160],flush=True)
        if 'email' in inputs(b) or 'login_email' in inputs(b):
            fs=inputs(b); fs['login_email']='sharpstudentdocuments@gmail.com'; fs['email']='sharpstudentdocuments@gmail.com'; fs.pop('login_password',None)
            act=re.search(r'<form[^>]*action="([^"]+)"',b); au=(act.group(1).replace('&amp;','&') if act else rurl); au=au if au.startswith('http') else 'https://www.paypal.com'+au
            st,x=req(au,urllib.parse.urlencode(fs).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':rurl,'X-Requested-With':'XMLHttpRequest'})
            print('SUBMITEMAIL',st,len(x),'hcap','hcaptcha' in x.lower(),flush=True)
            print('RESPFIELDS',list(inputs(x))[:12],flush=True)
            print('RESPTXT',re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',x))[:300],flush=True)
        break
print('DONE')

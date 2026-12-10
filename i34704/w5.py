import re,http.cookiejar,urllib.request,urllib.parse,time,json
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
def forms(b):
    out=[]
    for m in re.finditer(r'<form[^>]*>',b):
        a=dict(re.findall(r'([\w\-:.=]+)="([^"]*)"',m.group(0)))
        out.append((a.get('action',''),a.get('name',''),a.get('method','')))
    return out
def inputs(b):
    d={}
    for m in re.finditer(r'<input[^>]*>',b):
        a=dict(re.findall(r'([\w\-:.=]+)="([^"]*)"',m.group(0)))
        if a.get('name'): d[a['name']]=(a.get('type',''),a.get('value',''))
    return d
SIGN='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
b=None
for i in range(8):
    st,b=req(SIGN); print('GET',i,st,len(b),'login_email' in b,flush=True)
    if st==200 and 'login_email' in b: break
    m=re.search(r"'cookie':'([^']+)'",b); ddc=m.group(1) if m else None
    fs={}
    for mm in re.finditer(r'<input[^>]*>',b):
        a=dict(re.findall(r'([\w\-:.=]+)="([^"]*)"',mm.group(0)))
        if a.get('name'): fs[a['name']]=a.get('value','')
    if not ddc: time.sleep(3); continue
    f2=dict(fs); f2['YWRzZGRjb29raWU=']=ddc
    st2,b2=req(SIGN+'&adsddcaptcha=1',urllib.parse.urlencode(f2).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':SIGN})
    print(' POST2',st2,len(b2),'login_email' in b2,flush=True)
    if st2==200 and 'login_email' in b2: b=b2; break
    time.sleep(3)
if not b or 'login_email' not in b: print('FAIL'); raise SystemExit
bf=inputs(b); act=[f for f in forms(b) if 'login_email' in b][0][0] if True else '/signin'
act=forms(b)[0][0] if forms(b) else '/signin'
base={k:v[1] for k,v in bf.items()}
base['login_email']='sharpstudentdocuments@gmail.com'; base.pop('login_password',None)
au='https://www.paypal.com'+act if act.startswith('/') else act
st,x=req(au,urllib.parse.urlencode(base).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':SIGN,'X-Requested-With':'XMLHttpRequest'})
print('EMAIL',st,len(x),flush=True)
print('INPUTS',json.dumps({k:v[0] for k,v in inputs(x).items()}),flush=True)
print('FORMS',forms(x)[:4],flush=True)
links=re.findall(r'href="([^"]+)"',x)
cand=[l for l in links if re.search(r'forgot|trouble|reset|recover|problem|help',l,re.I)]
print('LINKS',cand[:10],flush=True)
txt=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',x))
i=txt.lower().find('password')
print('SNIP',txt[max(0,i-200):i+300] if i>=0 else txt[:300],flush=True)
print('HAS',{'pw':('login_password' in x),'pwd':('password' in x.lower()),'hcap':('hcaptcha' in x.lower())},flush=True)
open('/tmp/pw.html','w').write(x)
print('DONE')

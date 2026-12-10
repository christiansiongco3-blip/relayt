import re,http.cookiejar,urllib.request,urllib.parse,time,json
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
SIGN='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
st,b=req(SIGN); print('SIGN',st,len(b),'login_email' in b,flush=True)
if 'login_email' not in b: raise SystemExit
fs=inputs(b); fs.pop('login_password',None); fs['login_email']='sharpstudentdocuments@gmail.com'
act=re.search(r'<form[^>]*action="([^"]+)"',b); act=act.group(1) if act else '/signin'
au='https://www.paypal.com'+act if act.startswith('/') else act
st,x=req(au,urllib.parse.urlencode(fs).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':SIGN,'X-Requested-With':'XMLHttpRequest'})
print('EMAIL',st,len(x),flush=True)
try:
    j=json.loads(x); html=j.get('htmlResponse','') or x
except Exception:
    html=x
print('HTMLSTART',html[:400].replace('\n',' '),flush=True)
cf=inputs(html); print('CHFIELDS',list(cf),flush=True)
catch=re.findall(r'<form[^>]*action="([^"]+)"',html); print('CACT',catch[:2],flush=True)
# extract iframe / sitekey / data flags
print('HCAP','hcaptcha' in html.lower(),'authchallenge_response' in html,flush=True)
for key in ['captcha','hcaptcha','authchallenge_response']:
    pass
# attempt 1: POST challenge form empty
act2=catch[0].replace('&amp;','&') if catch else '/auth/validatecaptcha'
au2=act2 if act2.startswith('http') else 'https://www.paypal.com'+act2
p=dict(cf)
for delay in [0,6]:
    if delay: time.sleep(delay)
    st2,x2=req(au2,urllib.parse.urlencode(p).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':SIGN,'X-Requested-With':'XMLHttpRequest'})
    print('CHPOST d',delay,st2,len(x2),flush=True)
    try:
        jj=json.loads(x2); h2=jj.get('htmlResponse','') or x2
    except Exception: h2=x2
    print(' RESP',re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',h2))[:300],flush=True)
    print('  HAS hcap','hcaptcha' in h2.lower(),'pw','login_password' in h2,flush=True)
print('DONE')

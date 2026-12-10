import re, http.cookiejar, urllib.request, urllib.parse, json, sys, asyncio
from playwright.async_api import async_playwright
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
cj=http.cookiejar.CookieJar()
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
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
U='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
st,t=go(U)
if 'login_email' not in t:
    f=fields(t); st,t=go('https://www.paypal.com/signin?adsddcaptcha=1',f)
print('SIGNIN',st,'login_email' in t)
base=fields(t)
email='yumeddio@outlook.com'
data=dict(base); data['login_email']=email
st,resp=go(U,data,{'X-Requested-With':'XMLHttpRequest','Accept':'application/json, text/plain, */*','Referer':U})
print('EMAILSTEP',st)
try: j=json.loads(resp); html=j.get('htmlResponse',resp)
except Exception: html=resp
open('i30475/captcha.html','w').write(html)
cf=fields(html)
print('CF',list(cf))
m=re.search(r'data-csrf="([^"]*)"',html); print('datacsrf',m.group(1)[:20] if m else None)
m=re.search(r'siteKey=([0-9a-f\-]+)',html); print('sitekey',m.group(1) if m else None)

async def solve(html):
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=False,args=['--no-sandbox','--disable-dev-shm-usage'])
        ctx=await b.new_context(locale='en-US')
        pg=await ctx.new_page()
        # route the parent document at paypal.com so relative URLs + origin work
        await ctx.route('https://www.paypal.com/signin*', lambda route: route.fulfill(status=200,content_type='text/html',body=html))
        try: await pg.goto('https://www.paypal.com/signin?x=1',wait_until='domcontentloaded',timeout=60000)
        except Exception as ex: print('goto',repr(ex)[:80],flush=True)
        tok=''
        for i in range(70):
            await pg.wait_for_timeout(2000)
            try:
                tok=await pg.evaluate("()=>{const e=document.querySelector('input[name=authchallenge_response]')||document.querySelector('[name=authchallenge_response]');return e?e.value:'';}")
            except Exception: tok=''
            if i in (2,6,12,20,30,40):
                print(f'[{i}] tok{len(tok)} urls',flush=True)
                for fr in pg.frames:
                    try: print('   FR',fr.url[:110],flush=True)
                    except Exception: pass
            if tok: break
            if i in (4,10,18,28,40):
                for fr in pg.frames:
                    try: fu=fr.url or ''
                    except Exception: fu=''
                    if 'hcaptcha' in fu:
                        for sel in ['#checkbox','div#checkbox','.checkbox','[role=checkbox]']:
                            try:
                                el=await fr.query_selector(sel)
                                if el:
                                    await el.click(timeout=3000); print(f'[{i}] CLICK {sel}',flush=True); break
                            except Exception: pass
                        try:
                            bt2=await fr.inner_text('body')
                            print(f'[{i}] FRBODY {bt2[:140]!r}',flush=True)
                        except Exception: pass
                        break
        # also check frames for a token in case
        if not tok:
            try:
                await pg.screenshot(path='i30475/cap.png',full_page=True)
            except Exception: pass
        await b.close()
        return tok
tok=asyncio.run(solve(html))
print('TOKENLEN',len(tok),tok[:40])
open('i30475/token.txt','w').write(tok)
# submit /auth/validatecaptcha
if tok:
    d=dict(cf); d['authchallenge_response']=tok
    if 'continue' not in d: d['continue']='Continue'
    st2,resp2=go('https://www.paypal.com/auth/validatecaptcha',d,{'Referer':U,'Accept':'application/json, text/plain, */*','X-Requested-With':'XMLHttpRequest'})
    print('VALIDATE',st2,len(resp2),resp2[:300].replace('\n',' '))
    open('i30475/validate.txt','w').write(str(st2)+'\n'+resp2)
    # try password step
    d2=dict(base); d2['login_email']=email; d2['login_password']='Yuhani09'
    st3,resp3=go(U,d2,{'X-Requested-With':'XMLHttpRequest','Accept':'application/json, text/plain, */*','Referer':U})
    print('PWDSTEP',st3,len(resp3),resp3[:300].replace('\n',' '))
    open('i30475/pwdstep.txt','w').write(str(st3)+'\n'+resp3)
    st4,resp4=go('https://www.paypal.com/myaccount/home')
    print('MYACC',st4,len(resp4),'Log Out' in resp4,'log out' in resp4.lower(),resp4[:150].replace('\n',' '))

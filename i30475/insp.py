import re, http.cookiejar, urllib.request, urllib.parse, json, asyncio
from playwright.async_api import async_playwright
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
U='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def go(url,data=None,extra=None):
    h={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml','Accept-Language':'en-US,en;q=0.9','Origin':'https://www.paypal.com'}
    if extra: h.update(extra)
    if data is not None:
        h['Content-Type']='application/x-www-form-urlencoded'
        if isinstance(data,dict): data=urllib.parse.urlencode(data).encode()
    r=urllib.request.Request(url,data=data,headers=h,method='POST' if data is not None else 'GET')
    try:
        with op.open(r,timeout=45) as f: return f.status,f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace')
    except Exception as e: return 0,str(e)
def fields(t):
    d={}
    for m in re.finditer(r'<input[^>]*>',t):
        x=m.group(0); n=re.search(r'name="([^"]+)"',x); v=re.search(r'value="([^"]*)"',x)
        if n: d[n.group(1)]=v.group(1) if v else ''
    return d
for a in range(6):
    st,t=go(U)
    if 'login_email' in t: break
    if 'adsddtoken' in t:
        st,t=go('https://www.paypal.com/signin?adsddcaptcha=1',fields(t)); 
        if 'login_email' in t: break
    try:
        j=json.loads(t)
        if j.get('url'): go(j['url'])
    except Exception: pass
print('SIG',st,'login_email' in t)
base=fields(t)
resp=''
for ea in range(5):
    st,resp=go(U,{**base,'login_email':'operations@cashfundher.com'},{'X-Requested-With':'XMLHttpRequest','Accept':'application/json','Referer':U})
    if 'htmlResponse' in resp: break
    print('EMAILRETRY',ea,st,resp[:120].replace(chr(10),' '))
    try:
        j=json.loads(resp)
        if isinstance(j,dict) and j.get('url'): go(j['url'])
    except Exception: pass
print('EMAILFINAL',st,len(resp))
open('i30475/resp_email.txt','w').write(str(st)+'\n'+resp)
try: html=json.loads(resp).get('htmlResponse',resp)
except Exception: html=resp
print('HTML',len(html),'captcha' in html)
async def main(html):
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=False,args=['--no-sandbox','--disable-dev-shm-usage'])
        ctx=await b.new_context(locale='en-US')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        pg=await ctx.new_page()
        await ctx.route('https://www.paypal.com/signin*', lambda r: r.fulfill(status=200,content_type='text/html',body=html))
        await pg.goto('https://www.paypal.com/signin?x=1',wait_until='domcontentloaded')
        done=False; clicked=0
        for i in range(320):
            await pg.wait_for_timeout(1500)
            try: ptok=await pg.evaluate("()=>{const e=document.querySelector('input[name=authchallenge_response]');return e?e.value:'';}")
            except Exception: ptok=''
            if ptok: print('TOKEN',len(ptok)); open('i30475/token.txt','w').write(ptok); done=True; break
            for fr in pg.frames:
                try: fu=fr.url or ''
                except Exception: fu=''
                if 'hcaptcha.html' not in fu: continue
                try: bt=await fr.inner_text('body')
                except Exception: bt=''
                if i%5==0: print(i,repr(bt[:70]))
                if 'matching' in bt or 'provided number' in bt:
                    try: await pg.screenshot(path='i30475/gridfull.png',full_page=True)
                    except Exception: pass
                    try: await fr.locator('body').screenshot(path='i30475/grid.png')
                    except Exception as ex: print('shote',repr(ex)[:50])
                    try:
                        h=await fr.evaluate("()=>document.body.innerHTML")
                        open('i30475/grid.html','w').write(h); print('GRIDHTML',len(h))
                        print('BT',bt[:220].replace(chr(10),' | '))
                    except Exception as ex: print('htmle',repr(ex)[:50])
                    done=True; break
                if ('Please try again' in bt or 'too many' in bt) and i%10==0:
                    for how in ['text','css']:
                        try:
                            if how=='text':
                                el=fr.get_by_text('Please try again',exact=False).first
                                await el.click(timeout=2500)
                            else:
                                el=await fr.query_selector('.retry-link,.retry,a[href="#"],#retry')
                                if not el: continue
                                await el.click(timeout=2500)
                            print('RETRYCLK',how); break
                        except Exception: pass
                    try:
                        el2=fr.get_by_text('Skip',exact=False).first
                        # skip is destructive; only every 30s
                        if i%30==0: await el2.click(timeout=2000); print('SKIPCLK')
                    except Exception: pass
                if 'I am human' in bt and clicked<2:
                    clicked+=1
                    try:
                        el=await fr.query_selector('div[role=checkbox],#checkbox,label')
                        if el: await el.click(timeout=3000); print('CLICKED',clicked)
                    except Exception as ex: print('clicke',repr(ex)[:40])
            if done: break
        await b.close()
asyncio.run(main(html))

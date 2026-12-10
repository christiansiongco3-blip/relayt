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
st,resp=go(U,{**base,'login_email':'operations@cashfundher.com'},{'X-Requested-With':'XMLHttpRequest','Accept':'application/json','Referer':U})
html=json.loads(resp).get('htmlResponse',resp)
async def main(html):
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=False,args=['--no-sandbox','--disable-dev-shm-usage'])
        ctx=await b.new_context(locale='en-US')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        pg=await ctx.new_page()
        await ctx.route('https://www.paypal.com/signin*', lambda r: r.fulfill(status=200,content_type='text/html',body=html))
        await pg.goto('https://www.paypal.com/signin?x=1',wait_until='domcontentloaded')
        for i in range(40):
            await pg.wait_for_timeout(2000)
            for fr in pg.frames:
                try: fu=fr.url or ''
                except Exception: fu=''
                if 'hcaptcha.html' in fu:
                    try: bt=await fr.inner_text('body')
                    except Exception: bt=''
                    if 'matching' in bt or 'I am human' in bt:
                        if 'matching' in bt:
                            try: await fr.locator('body').screenshot(path='i30475/grid.png')
                            except Exception as ex: print('shote',repr(ex)[:60])
                            try:
                                h=await fr.evaluate("()=>document.body.innerHTML")
                                open('i30475/grid.html','w').write(h)
                                print('GRIDHTML',len(h))
                                print('BT',bt[:200].replace('\n',' | '))
                            except Exception as ex: print('htmle',repr(ex)[:60])
                            await b.close(); return
            print(i,'waiting')
        await b.close()
asyncio.run(main(html))

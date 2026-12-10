import asyncio, re, http.cookiejar, urllib.request, urllib.parse
from playwright.async_api import async_playwright
IPHONE={'user_agent':'Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1','viewport':{'width':390,'height':664},'device_scale_factor':3,'is_mobile':True,'has_touch':True}

def dd_session():
    cj=http.cookiejar.CookieJar()
    op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    ua=IPHONE['user_agent']
    hdr={'User-Agent':ua,'Accept':'text/html,application/xhtml+xml','Accept-Language':'en-US,en;q=0.9'}
    url='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
    try:
        req=urllib.request.Request(url,headers=hdr)
        with op.open(req,timeout=40) as f: body=f.read(); st=f.status
    except urllib.error.HTTPError as e: st=e.code; body=e.read()
    except Exception as e: print('DDGETEXC',repr(e)[:80],flush=True); return cj,False
    txt=body.decode(errors='replace')
    print('DDGET',st,len(body),'login_email' in txt,flush=True)
    if st==200 and 'login_email' in txt: return cj,True
    fields={}
    for m in re.finditer(r'<input[^>]*name="([^"]+)"[^>]*value="([^"]*)"',txt): fields[m.group(1)]=m.group(2)
    for m in re.finditer(r'<input[^>]*value="([^"]*)"[^>]*name="([^"]+)"',txt): fields.setdefault(m.group(2),m.group(1))
    print('DDFIELDS',list(fields.keys()),flush=True)
    if not fields: return cj,False
    data=urllib.parse.urlencode(fields).encode()
    hdr2=dict(hdr); hdr2['Content-Type']='application/x-www-form-urlencoded'; hdr2['Referer']=url
    try:
        req=urllib.request.Request('https://www.paypal.com/signin?adsddcaptcha=1',data=data,headers=hdr2,method='POST')
        with op.open(req,timeout=40) as f: body=f.read(); st=f.status
    except urllib.error.HTTPError as e: st=e.code; body=e.read()
    txt=body.decode(errors='replace')
    print('DDPOST',st,len(body),'login_email' in txt,'dd='+str([c.name for c in cj]),flush=True)
    return cj,('login_email' in txt)

async def main():
    cj,ok=dd_session()
    cookies=[]
    for c in cj:
        cookies.append({'name':c.name,'value':c.value,'domain':(c.domain or '.paypal.com'),'path':c.path or '/'})
    print('COOKIES_INJECT',[(c['name'],c['domain']) for c in cookies],flush=True)
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--disable-dev-shm-usage'])
        ctx=await b.new_context(**{k:v for k,v in IPHONE.items() if k in ('user_agent','viewport','device_scale_factor','is_mobile','has_touch')},locale='en-US',timezone_id='America/New_York')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        try: await ctx.add_cookies(cookies)
        except Exception as e: print('ADDCOOK',repr(e)[:100],flush=True)
        pg=await ctx.new_page()
        for url in ['https://www.paypal.com/signin?country.x=US&locale.x=en_US']:
            try: await pg.goto(url,wait_until='domcontentloaded',timeout=60000)
            except Exception as e: print('GOTO',repr(e)[:80],flush=True)
            await pg.wait_for_timeout(4000)
            try:
                has=await pg.query_selector('input#email,input[name=email]')
                body=await pg.inner_text('body')
                print('URL',pg.url[:120],'EMAILBOX',bool(has),'text',body[:200].replace('\n',' | '),flush=True)
                await pg.screenshot(path='w31122c.png')
            except Exception as e: print('CHK',repr(e)[:80],flush=True)
        await b.close()
asyncio.run(main())
print('DONE')

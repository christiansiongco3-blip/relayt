import urllib.request,http.cookiejar,re
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
cj=http.cookiejar.CookieJar()
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
for u in ['https://www.paypal.com/','https://www.paypal.com/us/home','https://www.paypal.com/signin','https://www.paypal.com/myaccount/transfer/homepage/send','https://developer.paypal.com/','https://www.paypal.com/webapps/mpp/home']:
    try:
        r=urllib.request.Request(u,headers={'User-Agent':UA,'Accept':'text/html'})
        with op.open(r,timeout=30) as f: st=f.status; b=f.read()
        print('U',st,len(b),'LE' if b'login_email' in b else '',u,flush=True)
    except urllib.error.HTTPError as e:
        print('U',e.code,len(e.read()),u,flush=True)
    except Exception as e: print('U 0',repr(e)[:60],u,flush=True)
print('COOKIES',[c.name for c in cj],flush=True)
import asyncio
from playwright.async_api import async_playwright
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
        c=await b.new_context(user_agent=UA,viewport={'width':390,'height':664},is_mobile=True,has_touch=True,locale='en-US')
        await c.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        pg=await c.new_page()
        for u in ['https://www.paypal.com/','https://www.paypal.com/signin?country.x=US&locale.x=en_US']:
            try:
                resp=await pg.goto(u,wait_until='domcontentloaded',timeout=45000)
                await pg.wait_for_timeout(3000)
                body=await pg.inner_text('body')
                has=await pg.query_selector('input#email,input[name=email]')
                print('P',resp.status if resp else '?',len(body),'BOX' if has else '',u,'|',body[:120].replace('\n',' '),flush=True)
            except Exception as e: print('PERR',repr(e)[:80],u)
        cks=await c.cookies(); print('PCOOK',[x['name'] for x in cks])
        await b.close()
asyncio.run(m())
print('DONE')

import asyncio
from playwright.async_api import async_playwright
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
        c=await b.new_context(user_agent=UA,viewport={'width':390,'height':664},is_mobile=True,has_touch=True,locale='en-US')
        await c.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        pg=await c.new_page()
        pg.on('console',lambda m: print('CONSOLE',m.text[:120],flush=True))
        try:
            resp=await pg.goto('https://www.paypal.com/signin?country.x=US&locale.x=en_US',wait_until='load',timeout=60000)
            print('status',resp.status if resp else '?',flush=True)
        except Exception as e: print('GOTO',repr(e)[:80])
        for i in range(8):
            await pg.wait_for_timeout(2500)
            html=await pg.evaluate("document.documentElement.outerHTML")
            cks=await c.cookies()
            forms=await pg.evaluate("[...document.querySelectorAll('form')].map(f=>f.id+'|'+f.action+'|'+[...f.querySelectorAll('input')].map(x=>x.name).join(','))")
            print('T',i,'html',len(html),'dd',any(x['name']=='datadome' for x in cks),'forms',forms,flush=True)
            if i==3: print('HTMLSNIP',html[:400].replace('\n',' '),flush=True)
            if any('email' in f for f in forms): print('GOTFORM'); break
            # attempt auto submit via JS
            try:
                r=await pg.evaluate("()=>{const f=document.querySelector('form');if(!f)return 'noform';f.submit();return 'submitted'}")
                print(' submit',r,flush=True)
            except Exception as e: print(' submit err',repr(e)[:60])
        await b.close()
asyncio.run(m())
print('DONE')

import asyncio
from playwright.async_api import async_playwright
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
async def m():
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--disable-dev-shm-usage'])
        c=await b.new_context(user_agent=UA,viewport={'width':390,'height':664},is_mobile=True,has_touch=True,locale='en-US',timezone_id='America/New_York')
        await c.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        pg=await c.new_page()
        try: await pg.goto('https://www.paypal.com/signin?country.x=US&locale.x=en_US',wait_until='domcontentloaded',timeout=60000)
        except Exception as e: print('GOTO',repr(e)[:80])
        for i in range(20):
            await pg.wait_for_timeout(1500)
            try:
                has=await pg.query_selector('input#email,input[name=email]')
                body=await pg.inner_text('body')
                url=pg.url
            except Exception: has=None; body=''; url=''
            print('T',i,'BOX' if has else '-',len(body),'|',body[:80].replace('\n',' '),flush=True)
            if has: print('EMAILBOX'); break
            if i==5:
                try: await pg.screenshot(path='dd5.png')
                except Exception: pass
                # try clicking any captcha checkbox frames
                for fr in pg.frames:
                    try:
                        for sel in ['#checkbox','.checkbox','[role=checkbox]','label']:
                            el=await fr.query_selector(sel)
                            if el: await el.click(timeout=2000); print('CLICK',sel,fr.url[:60]); break
                    except Exception: pass
        try: await pg.screenshot(path='ddend.png')
        except Exception: pass
        print('FINAL',pg.url[:120])
        await b.close()
asyncio.run(m())
print('DONE')

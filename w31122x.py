import asyncio
from playwright.async_api import async_playwright
UA='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
        c=await b.new_context(user_agent=UA,viewport={'width':1280,'height':800},locale='en-US')
        pg=await c.new_page()
        try: await pg.goto('https://www.paypal.com/signin?country.x=US&locale.x=en_US',wait_until='load',timeout=60000)
        except Exception: pass
        fr=None
        for i in range(10):
            await pg.wait_for_timeout(2000)
            for f in pg.frames:
                if 'geo.ddc' in (f.url or ''): fr=f
            if fr: break
        if not fr: print('NOFRAME'); return
        await pg.wait_for_timeout(4000)
        html=await fr.evaluate("document.documentElement.outerHTML")
        print('HTMLLEN',len(html),flush=True)
        print('HTML',html[:3000].replace('\n',' '),flush=True)
        try:
            await (await fr.query_selector('body')).screenshot(path='cap.png')
        except Exception as e: print('shoterr',repr(e)[:60])
        # also full page
        try: await pg.screenshot(path='page.png')
        except Exception: pass
        await b.close()
asyncio.run(main())
print('DONE')

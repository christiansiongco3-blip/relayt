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
        for i in range(8):
            await pg.wait_for_timeout(2000)
            for f in pg.frames:
                if 'geo.ddc' in (f.url or ''): fr=f
            if fr: break
        print('FRAME',bool(fr),flush=True)
        if not fr: print('NOFRAME'); return
        try:
            await fr.click('#captcha__puzzle__button',timeout=5000)
            print('clicked toggle',flush=True)
        except Exception as e: print('toggle err',repr(e)[:80],flush=True)
        await pg.wait_for_timeout(3000)
        info=await fr.evaluate("""()=>{
          const q=s=>[...document.querySelectorAll(s)].map(e=>e.tagName+'#'+e.id+'.'+e.className+' '+e.offsetWidth+'x'+e.offsetHeight);
          return {puzzle:q('[class*=puzzle]'),imgs:[...document.querySelectorAll('img')].map(i=>i.className+' '+i.naturalWidth+'x'+i.naturalHeight+' '+(i.src||'').slice(0,60)),cssbg:[...document.querySelectorAll('[style*=background]')].slice(0,5).map(e=>e.className+' '+getComputedStyle(e).backgroundImage.slice(0,120))};
        }""")
        print('PUZZLE',info['puzzle'],flush=True)
        print('IMGS',info['imgs'],flush=True)
        print('BG',info['cssbg'],flush=True)
        # iframe screenshot
        try:
            el=await fr.query_selector('#captcha-container, body')
            await el.screenshot(path='cap.png')
            import base64,os
            print('SHOT',os.path.getsize('cap.png'),flush=True)
            print('B64LEN',len(base64.b64encode(open('cap.png','rb').read())),flush=True)
        except Exception as e: print('shot err',repr(e)[:80],flush=True)
        await b.close()
asyncio.run(main())
print('DONE')

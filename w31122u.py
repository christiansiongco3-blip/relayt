import asyncio
from playwright.async_api import async_playwright
UA='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
        c=await b.new_context(user_agent=UA,viewport={'width':1280,'height':800},locale='en-US')
        pg=await c.new_page()
        try: await pg.goto('https://www.paypal.com/signin?country.x=US&locale.x=en_US',wait_until='load',timeout=60000)
        except Exception as e: print('GOTO',repr(e)[:80])
        for i in range(6):
            await pg.wait_for_timeout(3000)
            info=await pg.evaluate("""()=>{
              const out={forms:[],frames:[]};
              document.querySelectorAll('form').forEach(f=>out.forms.push(f.id+'|'+f.action));
              document.querySelectorAll('iframe').forEach(f=>out.frames.push(f.src||''));
              const c=document.querySelector('#captcha, .dd-captcha, [id*=captcha], [class*=captcha]');
              out.capHtml = c?c.outerHTML.slice(0,1500):'';
              out.canvas = [...document.querySelectorAll('canvas')].map(x=>[x.width,x.height,x.className]);
              out.img = [...document.querySelectorAll('img')].map(x=>[x.src.slice(0,120),x.naturalWidth,x.naturalHeight,x.className]);
              return out;}""")
            print('T',i,'forms',info['forms'][-1:] ,'iframes',info['frames'][:3],flush=True)
            print('  canvas',info['canvas'],flush=True)
            print('  imgs',info['img'][:6],flush=True)
            if info['frames']: break
        print('CAPHTML', (info.get('capHtml') or '')[:1200].replace('\n',' '),flush=True)
        await b.close()
asyncio.run(main())
print('DONE')

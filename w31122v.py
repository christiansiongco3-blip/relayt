import asyncio
from playwright.async_api import async_playwright
UA='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15'
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=True,args=['--no-sandbox','--disable-blink-features=AutomationControlled'])
        c=await b.new_context(user_agent=UA,viewport={'width':1280,'height':800},locale='en-US')
        pg=await c.new_page()
        try: await pg.goto('https://www.paypal.com/signin?country.x=US&locale.x=en_US',wait_until='load',timeout=60000)
        except Exception as e: print('GOTO',repr(e)[:60])
        for i in range(10):
            await pg.wait_for_timeout(2000)
            fr=None
            for f in pg.frames:
                if 'geo.ddc' in (f.url or ''): fr=f
            if not fr: print('T',i,'noframe',flush=True); continue
            try:
                info=await fr.evaluate("""()=>{
                  const o={};
                  o.title=document.title;
                  o.body=(document.body.innerText||'').slice(0,200);
                  o.canvas=[...document.querySelectorAll('canvas')].map(x=>[x.width,x.height,x.id,x.className]);
                  o.img=[...document.querySelectorAll('img')].map(x=>[x.src.slice(0,100),x.naturalWidth,x.naturalHeight,x.id,x.className]);
                  o.divs=[...document.querySelectorAll('div[id]')].slice(0,15).map(d=>d.id+':'+d.className+':'+(d.offsetWidth+'x'+d.offsetHeight));
                  o.inputs=[...document.querySelectorAll('input,button')].map(x=>x.tagName+'#'+x.id+'.'+x.className);
                  return o;}""")
                print('T',i,'title',info['title'],'body',info['body'].replace('\n',' ')[:100],flush=True)
                print('  canvas',info['canvas'],flush=True)
                print('  img',info['img'][:6],flush=True)
                print('  divs',info['divs'],flush=True)
                print('  inputs',info['inputs'],flush=True)
                if info['canvas'] or info['img']: break
            except Exception as e:
                print('T',i,'err',repr(e)[:80],flush=True)
        await b.close()
asyncio.run(main())
print('DONE')

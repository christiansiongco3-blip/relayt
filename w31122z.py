import asyncio,random,re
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
        await pg.wait_for_timeout(3500)
        # get handle and track boxes
        try:
            box=await fr.evaluate("""()=>{
              const s=document.querySelector('.slider'); const bg=document.querySelector('.sliderbg');
              const r=e=>{const b=e.getBoundingClientRect();return [b.x,b.y,b.width,b.height]};
              return {slider:s?r(s):null, bg:bg?r(bg):null, mask:document.querySelector('.sliderMask')?r(document.querySelector('.sliderMask')):null};
            }""")
            print('BOX',box,flush=True)
        except Exception as e: print('BOXERR',repr(e)[:80]); return
        s=box['slider']; bg=box['bg']
        if not s or not bg: print('NOELEM'); return
        # coordinates are relative to frame viewport; mouse acts on page coords -> add iframe offset
        try:
            fbox=await pg.evaluate("()=>{const f=[...document.querySelectorAll('iframe')].find(x=>(x.src||'').includes('geo.ddc')); if(!f)return null; const b=f.getBoundingClientRect(); return [b.x,b.y,b.width,b.height];}")
        except Exception: fbox=None
        print('IFRAME',fbox,flush=True)
        ox,oy=(fbox[0],fbox[1]) if fbox else (0,0)
        sx=ox+s[0]+s[2]/2; sy=oy+s[1]+s[3]/2
        tx=ox+bg[0]+bg[2]-2
        ty=sy
        print('DRAG',sx,sy,'->',tx,ty,flush=True)
        await pg.mouse.move(sx,sy)
        await pg.mouse.down()
        steps=28
        for i in range(1,steps+1):
            x=sx+(tx-sx)*i/steps + random.uniform(-1.2,1.2)
            y=sy+random.uniform(-1.0,1.0)
            await pg.mouse.move(x,y)
            await pg.wait_for_timeout(random.randint(18,42))
        await pg.mouse.up()
        print('DRAGGED',flush=True)
        for i in range(8):
            await pg.wait_for_timeout(2000)
            try:
                has=await pg.query_selector('input#email,input[name=email]')
                body=await pg.inner_text('body')
            except Exception: has=None; body=''
            frames=[f.url for f in pg.frames if 'geo.ddc' in (f.url or '')]
            print('T',i,'EMAILBOX' if has else '-','frame' if frames else 'noframe','body',body[:70].replace('\n',' '),flush=True)
            if has: print('SOLVED_LOGIN'); break
            if not frames and i>1: print('FRAME_GONE'); break
        try: await pg.screenshot(path='after.png')
        except Exception: pass
        await b.close()
asyncio.run(main())
print('DONE')

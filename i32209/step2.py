import asyncio, sys, os, json, http.cookiejar
from playwright.async_api import async_playwright
RECIP='support@yanobeauty.com'
DESK='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

def load_cookies():
    out=[]
    try:
        for ln in open('i32209/cookies.txt'):
            p=ln.rstrip('\n').split('\t')
            if len(p)>=7:
                out.append({'name':p[5],'value':p[6],'domain':p[0],'path':p[2] if p[2] else '/','secure':p[3]=='TRUE'})
    except Exception as e:
        print('nocookies',repr(e),flush=True)
    return out

async def dump(pg,tag,shot=False):
    try: b=await pg.inner_text('body')
    except Exception: b=''
    try: u=pg.url
    except Exception: u=''
    print(f'[{tag}] url={u[:160]}',flush=True)
    print(f'[{tag}] text={b[:500].replace(chr(10)," | ")}',flush=True)
    if shot:
        try: await pg.screenshot(path=f'i32209/{tag}.png',full_page=True)
        except Exception: pass

async def main():
    cks=load_cookies()
    print('CK',len(cks),flush=True)
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=os.environ.get('HEADLESS')=='1',args=['--no-sandbox','--disable-blink-features=AutomationControlled','--disable-dev-shm-usage'])
        ctx=await b.new_context(locale='en-US',user_agent=DESK,viewport={'width':1280,'height':900},timezone_id='America/New_York')
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        try: await ctx.add_cookies(cks)
        except Exception as e: print('addck',repr(e)[:80],flush=True)
        pg=await ctx.new_page()
        try: await pg.goto('https://www.paypal.com/myaccount/summary',wait_until='domcontentloaded',timeout=60000)
        except Exception as e: print('sumgoto',repr(e)[:60],flush=True)
        await pg.wait_for_timeout(6000); await dump(pg,'sum',True)
        body=''
        try: body=await pg.inner_text('body')
        except Exception: pass
        if 'log out' not in body.lower() and 'log in' in body.lower() and 'summary' not in (pg.url or ''):
            print('NOT_LOGGED',flush=True)
        # send money
        try: await pg.goto('https://www.paypal.com/myaccount/transfer/homepage/send',wait_until='domcontentloaded',timeout=60000)
        except Exception as e: print('sendgoto',repr(e)[:60],flush=True)
        await pg.wait_for_timeout(6000); await dump(pg,'send1',True)
        # recipient
        filled=False
        for sel in ['input#fn','input[name=recipient]','input[placeholder*="email" i]','input[placeholder*="name" i]','input[type=email]']:
            try:
                el=await pg.query_selector(sel)
                if el:
                    await el.click(); await el.type(RECIP,delay=40); print('RECIP',sel,flush=True); filled=True; break
            except Exception: pass
        await pg.wait_for_timeout(3000)
        if filled:
            for sel in ['button:has-text("Next")','button:has-text("Continue")','button#btnNext']:
                try:
                    bb=await pg.query_selector(sel)
                    if bb: await bb.click(); print('NEXT',sel,flush=True); break
                except Exception: pass
            await pg.wait_for_timeout(5000); await dump(pg,'send2',True)
        # amount
        for sel in ['input#amount','input[name=amount]','input[inputmode=decimal]','input[type=number]','input[placeholder*="0.00"]']:
            try:
                el=await pg.query_selector(sel)
                if el:
                    await el.click(); await el.fill(''); await el.type('9.00',delay=50); print('AMT',sel,flush=True); break
            except Exception: pass
        await pg.wait_for_timeout(2500)
        for sel in ['button:has-text("Next")','button:has-text("Continue")']:
            try:
                bb=await pg.query_selector(sel)
                if bb: await bb.click(); print('NEXT2',sel,flush=True); break
            except Exception: pass
        await pg.wait_for_timeout(6000); await dump(pg,'send3',True)
        for sel in ['button:has-text("Send Money")','button:has-text("Send")','button:has-text("Confirm")']:
            try:
                bb=await pg.query_selector(sel)
                if bb: await bb.click(); print('SENDCLK',sel,flush=True); await pg.wait_for_timeout(12000); await dump(pg,'send4',True); break
            except Exception: pass
        try: await pg.screenshot(path='i32209/final.png',full_page=True)
        except Exception: pass
        await b.close()
asyncio.run(main())

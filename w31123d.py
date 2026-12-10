import asyncio,urllib.request,os
from playwright.async_api import async_playwright
UA='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15'
DIG={'zero':'0','one':'1','two':'2','three':'3','four':'4','five':'5','six':'6','seven':'7','eight':'8','nine':'9'}
def asr(path):
    from pocketsphinx import get_model_path, AudioFile
    mp=get_model_path()
    print('MP',mp,os.listdir(mp)[:10],flush=True)
    for cand in [os.path.join(mp,'en-us'),os.path.join(mp,'en-us','en-us')]:
        if os.path.isdir(cand): print('CAND',cand,os.listdir(cand)[:8],flush=True)
    tries=[]
    for kw in [dict(),dict(hmm=os.path.join(mp,'en-us','en-us')),dict(hmm=os.path.join(mp,'en-us'))]:
        try:
            cfg=AudioFile(audio_file=path, lm=None, jsgf='digits.gram', dict='digits.dict', samprate=16000, **kw)
            out=' '.join(str(p) for p in cfg)
            tries.append((kw.get('hmm','default'),out))
        except Exception as e:
            tries.append((kw.get('hmm','default'),'ERR '+repr(e)[:90]))
    for t in tries: print('ASRTRY',t,flush=True)
    best=''
    for k,v in tries:
        if not v.startswith('ERR') and len(v)>len(best): best=v
    return best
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
        await pg.wait_for_timeout(2500)
        src=await fr.evaluate("()=>{const a=document.querySelector('audio.audio-captcha-track');return a?a.src:''}")
        print('AUDIOSRC',src,flush=True)
        if not src: print('NOAUDIO'); return
        urllib.request.urlretrieve(src,'cap.wav'); print('WAV',os.path.getsize('cap.wav'),flush=True)
        text=asr('cap.wav'); print('ASR',text,flush=True)
        digits=''.join(DIG.get(w,'') for w in text.split() if w in DIG)
        print('DIGITS',digits,len(digits),flush=True)
        try:
            await fr.click('#captcha__audio__button'); await pg.wait_for_timeout(1000)
        except Exception: pass
        if len(digits)>=4:
            ins=await fr.query_selector_all('.audio-captcha-inputs')
            print('NINPUTS',len(ins),flush=True)
            for i,el in enumerate(ins[:len(digits)]):
                await el.click(); await el.type(digits[i],delay=50)
            print('FILLED',digits,flush=True)
            try: await fr.click('.audio-captcha-submit-button'); print('SUBMITTED')
            except Exception as e: print('suberr',repr(e)[:60])
            for k in range(10):
                await pg.wait_for_timeout(2000)
                has=await pg.query_selector('input#email,input[name=email]')
                frames=[f.url for f in pg.frames if 'geo.ddc' in (f.url or '')]
                body=await pg.inner_text('body')
                print('T',k,'EMAILBOX' if has else '-','frame' if frames else 'noframe',body[:50].replace('\n',' '),flush=True)
                if has: print('SOLVED'); break
        await b.close()
asyncio.run(main())
print('DONE')

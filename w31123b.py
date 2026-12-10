import asyncio,urllib.request,os
from playwright.async_api import async_playwright
UA='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15'
DIG={'zero':'0','one':'1','two':'2','three':'3','four':'4','five':'5','six':'6','seven':'7','eight':'8','nine':'9'}
def asr(path):
    try:
        from pocketsphinx import AudioFile, get_model_path
        mp=get_model_path()
        cfg=AudioFile(audio_file=path, hmm=os.path.join(mp,'en-us'), lm=None, jsgf='digits.gram', dict='digits.dict', samprate=8000)
        words=[]
        for phrase in cfg:
            words.append(str(phrase))
        return ' '.join(words)
    except Exception as e:
        return 'ERR '+repr(e)[:120]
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
        if src:
            try:
                urllib.request.urlretrieve(src,'cap.wav'); print('WAV',os.path.getsize('cap.wav'),flush=True)
            except Exception as e: print('WAVERR',repr(e)[:100])
            text=asr('cap.wav'); print('ASR',text,flush=True)
            digits=''.join(DIG.get(w,'') for w in text.split())
            print('DIGITS',digits,len(digits),flush=True)
        # dump status and try clicking audio button to activate
        try:
            await fr.click('#captcha__audio__button'); print('AUDIO_TAB')
            await pg.wait_for_timeout(1500)
        except Exception as e: print('audiotab err',repr(e)[:60])
        await b.close()
asyncio.run(main())
print('DONE')

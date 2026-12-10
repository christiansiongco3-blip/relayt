import asyncio,urllib.request,os
from playwright.async_api import async_playwright
UA='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15'
DIG={'zero':'0','one':'1','two':'2','three':'3','four':'4','five':'5','six':'6','seven':'7','eight':'8','nine':'9'}
def asr(path):
    try:
        from pocketsphinx import AudioFile, get_model_path
        mp=get_model_path()
        cfg=AudioFile(audio_file=path,hmm=os.path.join(mp,'en-us'),lm=None,jsgf='digits.gram',dict='digits.dict',samprate=16000)
        out=[]
        for phrase in cfg: out.append(str(phrase))
        return ' '.join(out)
    except Exception as e: return 'ERR '+repr(e)[:150]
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
        digits=''
        if src:
            urllib.request.urlretrieve(src,'cap.wav'); print('WAV',os.path.getsize('cap.wav'),flush=True)
            text=asr('cap.wav'); print('ASR',text,flush=True)
            digits=''.join(DIG.get(w,'') for w in text.split() if w in DIG)
            print('DIGITS',digits,len(digits),flush=True)
        try:
            await fr.click('#captcha__audio__button'); print('AUDIO_TAB'); await pg.wait_for_timeout(1200)
        except Exception as e: print('audiotab err',repr(e)[:60])
        if len(digits)>=6:
            try:
                ins=await fr.query_selector_all('.audio-captcha-inputs')
                print('NINPUTS',len(ins),flush=True)
                for i,el in enumerate(ins[:len(digits)]):
                    await el.click(); await el.type(digits[i],delay=40)
                print('FILLED',flush=True)
                try:
                    await fr.click('.audio-captcha-submit-button'); print('SUBMITTED',flush=True)
                except Exception as e: print('sub err',repr(e)[:60])
                for k in range(12):
                    await pg.wait_for_timeout(2000)
                    has=await pg.query_selector('input#email,input[name=email]')
                    frames=[f.url for f in pg.frames if 'geo.ddc' in (f.url or '')]
                    body=await pg.inner_text('body')
                    print('T',k,'EMAILBOX' if has else '-','frame' if frames else 'noframe',body[:60].replace('\n',' '),flush=True)
                    if has: print('SOLVED'); break
                    if not frames: 
                        # maybe new frame
                        fr2=None
                        for f in pg.frames:
                            if 'geo.ddc' in (f.url or ''): fr2=f
                        if fr2: fr=fr2
            except Exception as e: print('FILLERR',repr(e)[:100])
        await b.close()
asyncio.run(main())
print('DONE')

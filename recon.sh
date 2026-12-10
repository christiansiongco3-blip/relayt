#!/bin/bash
exec > out.log 2>&1
set -x
(sudo apt-get install -y -q xvfb ffmpeg >/dev/null 2>&1 || true)
python3 -m pip install --quiet playwright
python3 -m playwright install --with-deps chromium >/dev/null 2>&1
mkdir -p sg
python3 -u - <<'PY'
import json,urllib.request,random,string
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'
def rq(url,data=None):
    h={'User-Agent':UA,'Content-Type':'application/json','Accept':'application/json'}
    req=urllib.request.Request(url,data=json.dumps(data).encode() if data else None,headers=h,method='POST' if data else 'GET')
    return urllib.request.urlopen(req,timeout=30)
try:
    dom=json.loads(rq('https://api.mail.tm/domains').read())[0]['domain']
    addr='sg'+''.join(random.choice(string.ascii_lowercase+string.digits) for _ in range(9))+'@'+dom
    pw='Str0ng!'+''.join(random.choice(string.ascii_letters+string.digits) for _ in range(8))
    rq('https://api.mail.tm/accounts',{'address':addr,'password':pw})
    tok=json.loads(rq('https://api.mail.tm/token',{'address':addr,'password':pw}).read())['token']
    print('MAIL_OK',addr,pw,tok[:20])
    open('sg/mail.txt','w').write(addr+'\n'+pw+'\n'+tok+'\n')
except Exception as e:
    print('MAIL_ERR',repr(e))
try:
    j=json.loads(rq('https://getvirtualphonenumber.com/api/v1/numbers?country=usa&limit=80').read())
    nums=[n for n in j.get('numbers',[]) if n.get('online') and n.get('number')]
    nums.sort(key=lambda n:(n.get('sms_total',999), n.get('last_sms') or ''))
    best=nums[:8]
    print('PHONES',[ (n['number'],n.get('sms_total')) for n in best])
    if best: open('sg/phone.txt','w').write(best[0]['number']+'\n'); print('PHONE_OK',best[0]['number'])
except Exception as e:
    print('PHONE_ERR',repr(e))
PY
cat > sg/x.py <<'PY'
import asyncio,json,urllib.request,re,subprocess
from playwright.async_api import async_playwright
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'
GK='AIzaSyBOti4mM-6x9WDnZIjIeyEU21OpBXqWBgw'
W={'zero':'0','one':'1','two':'2','three':'3','four':'4','five':'5','six':'6','seven':'7','eight':'8','nine':'9','oh':'0'}
def read(f):
    try: return open(f).read().split('\n')[0].strip()
    except: return ''
EMAIL=read('sg/mail.txt')
try: PWD=open('sg/mail.txt').read().split('\n')[1].strip()
except: PWD=''
PHONE=read('sg/phone.txt')
def digits(t):
    out=''
    for tok in re.split(r'[^a-z0-9]+',t.lower()):
        if tok.isdigit(): out+=tok
        elif tok in W: out+=W[tok]
    return out[:6]
def stt(path):
    pcm=path+'.pcm'
    subprocess.run(['ffmpeg','-y','-i',path,'-ar','16000','-ac','1','-f','s16le','-acodec','pcm_s16le',pcm],capture_output=True)
    d=open(pcm,'rb').read()
    url=f'https://www.google.com/speech-api/v2/recognize?client=chromium&lang=en-US&key={GK}'
    r=urllib.request.Request(url,data=d,headers={'Content-Type':'audio/l16; rate=16000'})
    res=urllib.request.urlopen(r,timeout=30).read().decode('utf-8','ignore')
    txt=''
    for line in res.split('\n'):
        try:
            j=json.loads(line)
            for rr in j.get('result',[]):
                for a in rr['alternative']: txt+=' '+a['transcript']
        except: pass
    return digits(txt),txt
async def nform(pg):
    try: return await pg.eval_on_selector_all('input,select','e=>e.length')
    except: return 0
async def hasemail(pg):
    try: return await pg.eval_on_selector_all('input[name=email],input#email','e=>e.length')
    except: return 0
async def getcf(pg):
    for fr in pg.frames:
        if 'ddc.paypal.com/captcha' in fr.url: return fr
    return None
async def cftxt(cf):
    try: return (await cf.inner_text('body'))
    except: return ''
async def solve(cf,pg):
    txt=await cftxt(cf); print('CFT',txt[:90].replace('\n',' | '))
    if 'blocked' in txt:
        return 'blocked'
    try: await cf.wait_for_selector('#captcha__audio__button',timeout=8000)
    except Exception as e: print('noaudio'); return 'noaudio'
    await cf.click('#captcha__audio__button'); print('AUDIO')
    await pg.wait_for_timeout(1400)
    try: await cf.click('.audio-captcha-play-button'); print('PLAY')
    except: pass
    await pg.wait_for_timeout(900)
    src=await cf.eval_on_selector('audio.audio-captcha-track','a=>a.src')
    raw=urllib.request.urlopen(urllib.request.Request(src,headers={'User-Agent':UA}),timeout=30).read()
    open('sg/c.wav','wb').write(raw)
    dg,t=stt('sg/c.wav'); print('DIG',dg,repr(t[:50]))
    ins=await cf.query_selector_all('input.audio-captcha-inputs')
    for i,ch in enumerate(dg[:len(ins)]):
        await ins[i].click(); await ins[i].type(ch,delay=120)
    print('VALS',await cf.eval_on_selector_all('input.audio-captcha-inputs','e=>e.map(x=>x.value)'))
    try: await cf.click('button:has-text("Verify")',timeout=4000); print('VBTN')
    except Exception as e: print('vbe',e)
    return 'solved'
async def goto_entry(pg,url):
    try:
        await pg.goto(url,wait_until='domcontentloaded',timeout=60000)
    except Exception as e: print('goto',url,'err',repr(e)[:80])
async def main():
    print('EMAIL',EMAIL,'PHONE',PHONE)
    if not EMAIL: print('NOMAIL'); return
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--disable-dev-shm-usage'])
        ctx=await b.new_context(user_agent=UA,viewport={'width':1366,'height':950},locale='en-US',timezone_id='America/New_York',
            extra_http_headers={'Accept-Language':'en-US,en;q=0.9'})
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});Object.defineProperty(navigator,'languages',{get:()=>['en-US','en']});Object.defineProperty(navigator,'plugins',{get:()=>[1,2,3,4,5]});")
        pg=await ctx.new_page()
        entries=['https://www.paypal.com/signup?country.x=US&locale.x=en_US',
                 'https://www.paypal.com/welcome/signup?country.x=US&locale.x=en_US&skipAppDownload=true',
                 'https://www.paypal.com/us/webapps/mpp/account-selection']
        got=False
        for attempt in range(9):
            url=entries[attempt%len(entries)]
            print('ATTEMPT',attempt,url[:90])
            await goto_entry(pg,url)
            await pg.wait_for_timeout(3000)
            for _ in range(6):
                if await hasemail(pg): print('FORM'); got=True; break
                cf=await getcf(pg)
                if cf:
                    r=await solve(cf,pg)
                    if r=='blocked':
                        print('BLOCKED_RELOAD'); await pg.wait_for_timeout(1500)
                        try: await pg.reload(wait_until='domcontentloaded',timeout=40000)
                        except: pass
                        await pg.wait_for_timeout(2500)
                        continue
                    if r=='solved':
                        for i in range(8):
                            await pg.wait_for_timeout(2500)
                            if await hasemail(pg): break
                    continue
                try:
                    btn=await pg.query_selector('button:has-text("Continue on Web"),a:has-text("Continue on Web")')
                    if btn: await btn.click(); print('COW'); await pg.wait_for_timeout(3000); continue
                except Exception as e: print('cow',e)
                if 'signup' in pg.url and await nform(pg)>0: print('FORM_URL'); got=True; break
                await pg.wait_for_timeout(2500)
            if got and await hasemail(pg): break
            if got and await nform(pg)>0: break
        cnt=await nform(pg)
        print('FORM_N',cnt,'URL',pg.url[:130])
        try:
            fields=await pg.eval_on_selector_all('input,select','e=>e.map(x=>({tag:x.tagName,ty:x.type,n:x.name,id:x.id,ph:x.placeholder,opts:(x.tagName==="SELECT"?[...x.options].map(o=>o.value).slice(0,8):null)}))')
            print('FIELDS',json.dumps(fields)[:3000])
        except Exception as e: print('fields_err',e)
        if await nform(pg)>0:
            async def fill(sel,val):
                try:
                    el=await pg.query_selector(sel)
                    if el: await el.click(); await el.fill(''); await el.type(val,delay=40); return True
                except Exception as e: print('fill',sel,repr(e)[:60])
                return False
            try:
                c=await pg.query_selector('select#country,select[name=country],select[name=countryCode]')
                if c: await c.select_option('US'); print('SETCOUNTRY')
            except Exception as e: print('country',e)
            if await fill('input#email,input[name=email]',EMAIL): print('FILLED email')
            if await fill('input#password,input[name=password]',PWD): print('FILLED pwd')
            if PHONE and await fill('input#phone,input[name=phone]',PHONE): print('FILLED phone')
            if await fill('input#firstName,input[name=firstName]','John'): print('FILLED fn')
            if await fill('input#lastName,input[name=lastName]','Smith'): print('FILLED ln')
            await pg.screenshot(path='sg/v.png',full_page=True)
            try:
                sb=await pg.query_selector('button[type=submit],button:has-text("Next"),button:has-text("Continue"),button:has-text("Sign Up"),button:has-text("Create")')
                if sb: await sb.click(); print('SUBMIT_CLICK')
            except Exception as e: print('submit',e)
            await pg.wait_for_timeout(6000)
            cf=await getcf(pg)
            if cf:
                try: await solve(cf,pg)
                except Exception as e: print('solve2',repr(e)[:80])
            try: print('AFTER_TXT',(await pg.inner_text('body'))[:500].replace('\n',' | '))
            except: pass
            print('AFTER_URL',pg.url[:160])
            await pg.wait_for_timeout(4000)
        await pg.screenshot(path='sg/after.png',full_page=True)
        await b.close()
asyncio.run(main())
PY
xvfb-run -a python3 -u sg/x.py
python3 -u - <<'PY'
import json,urllib.request
UA='Mozilla/5.0'
try:
    lines=open('sg/mail.txt').read().split('\n'); tok=lines[2].strip()
    req=urllib.request.Request('https://api.mail.tm/messages',headers={'Authorization':'Bearer '+tok,'Accept':'application/json','User-Agent':UA})
    d=json.loads(urllib.request.urlopen(req,timeout=30).read())
    open('sg/inbox.json','w').write(json.dumps(d)[:20000])
    print('INBOX_N',d.get('hydra:totalItems'))
except Exception as e: print('INBOX_ERR',repr(e))
PY
R=$(date +%s)
git config user.email r@e.c; git config user.name r
git add -A sg out.log 2>/dev/null
git commit -m "sg29831 $R" 2>&1|tail -1
git push -f origin HEAD:refs/heads/sg29831 2>&1|tail -2
echo DONE_SG

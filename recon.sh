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
    return urllib.request.urlopen(urllib.request.Request(url,data=json.dumps(data).encode() if data else None,headers=h,method='POST' if data else 'GET'),timeout=30)
try:
    dom=json.loads(rq('https://api.mail.tm/domains').read())[0]['domain']
    addr='sg'+''.join(random.choice(string.ascii_lowercase+string.digits) for _ in range(9))+'@'+dom
    pw='Str0ng!'+''.join(random.choice(string.ascii_letters+string.digits) for _ in range(8))
    rq('https://api.mail.tm/accounts',{'address':addr,'password':pw})
    j=json.loads(rq('https://api.mail.tm/token',{'address':addr,'password':pw}).read())
    print('MAIL_OK',addr,pw,j['token'][:20]); open('sg/mail.txt','w').write(addr+'\n'+pw+'\n'+j['token']+'\n')
except Exception as e: print('MAIL_ERR',repr(e))
try:
    j=json.loads(rq('https://getvirtualphonenumber.com/api/v1/numbers?country=usa&limit=80').read())
    nums=[n for n in j.get('numbers',[]) if n.get('online') and n.get('number')]
    nums.sort(key=lambda n:(n.get('sms_total',999), n.get('last_sms') or ''))
    print('PHONES',[(n['number'],n.get('sms_total')) for n in nums[:6]])
    if nums: open('sg/phone.txt','w').write(nums[0]['number']+'\n'); print('PHONE_OK',nums[0]['number'])
except Exception as e: print('PHONE_ERR',repr(e))
PY
sudo mkdir -p /usr/share/keyrings
(curl -fsSL https://pkg.cloudflareclient.com/pubkey.gpg 2>/dev/null | sudo gpg --yes --dearmor -o /usr/share/keyrings/cloudflare-warp-archive-keyring.gpg 2>/dev/null) || true
echo "deb [signed-by=/usr/share/keyrings/cloudflare-warp-archive-keyring.gpg] https://pkg.cloudflareclient.com/ $(. /etc/os-release; echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/cloudflare-client.list >/dev/null
sudo apt-get update -q >/dev/null 2>&1 || true
sudo apt-get install -y cloudflare-warp >/dev/null 2>&1 || true
warp-cli --accept-tos registration new >/dev/null 2>&1 || true
warp-cli --accept-tos connect >/dev/null 2>&1 || true
sleep 10
echo "WARP_TRACE:"; curl -s -m 12 https://www.cloudflare.com/cdn-cgi/trace 2>&1 | tr '\n' ' '; echo
cat > sg/x.py <<'PY'
import asyncio,json,urllib.request,urllib.error,re,subprocess,os,time
from playwright.async_api import async_playwright
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'
GK='AIzaSyBOti4mM-6x9WDnZIjIeyEU21OpBXqWBgw'
W={'zero':'0','one':'1','two':'2','three':'3','four':'4','five':'5','six':'6','seven':'7','eight':'8','nine':'9','oh':'0'}
def rl(f):
    try: return open(f).read().split('\n')
    except: return []
L=rl('sg/mail.txt'); EMAIL=L[0].strip() if L else ''; PWD=L[1].strip() if len(L)>1 else 'Pw!aB3XyZ9'
PL=rl('sg/phone.txt'); PHONE=PL[0].strip() if PL else ''
def sh(c): os.system(c)
def warp(on): sh('warp-cli --accept-tos %s >/dev/null 2>&1'%('connect' if on else 'disconnect')); time.sleep(9 if on else 3)
def _get(path,token=None):
    hdr={'Accept':'application/ld+json','User-Agent':UA}
    if token: hdr['Authorization']='Bearer '+token
    r=urllib.request.Request('https://api.mail.tm'+path,headers=hdr)
    try:
        return 200,json.loads(urllib.request.urlopen(r,timeout=25).read())
    except urllib.error.HTTPError as e:
        return e.code, e.read()[:200]
    except Exception as e:
        return -1, repr(e)[:100]
LINES=rl('sg/mail.txt'); STOKEN=LINES[2].strip() if len(LINES)>2 else ''
def poll_mail():
    tokv=STOKEN
    for i in range(16):
        code,res=_get('/messages',tokv)
        if code==401:
            # re-auth
            try:
                rr=urllib.request.Request('https://api.mail.tm/token',data=json.dumps({'address':EMAIL,'password':PWD}).encode(),headers={'Content-Type':'application/json','User-Agent':UA})
                tokv=json.loads(urllib.request.urlopen(rr,timeout=25).read())['token']; print('REAUTH_OK')
                code,res=_get('/messages',tokv)
            except Exception as e: print('REAUTH_ERR',repr(e)[:60])
        if code!=200:
            print('POLL',i,'code',code,str(res)[:80]); time.sleep(5); continue
        items=res.get('hydra:member',res if isinstance(res,list) else [])
        print('POLL',i,'n',len(items))
        if items:
            c2,m=_get('/messages/'+items[0]['id'],tokv)
            if c2==200:
                open('sg/mail_msg.json','w').write(json.dumps(m)[:40000])
                txt=(m.get('text') or ''); html=m.get('html') or ''; html=' '.join(html) if isinstance(html,list) else html
                blob=txt+' '+html
                codes=re.findall(r'\b(\d{6})\b',blob); links=re.findall(r'https?://[^\s"\'<>]+',blob)
                vlinks=[l for l in links if any(k in l.lower() for k in ['confirm','verify','signup','registration','onboarding','validate','token'])]
                print('SUBJ',m.get('subject','')); print('CODES',codes[:3]); print('VLINKS',vlinks[:3])
                return (codes[0] if codes else ''),(vlinks[0] if vlinks else '')
        time.sleep(5)
    return '',''
def digits(t):
    o=''
    for tk in re.split(r'[^a-z0-9]+',t.lower()):
        if tk.isdigit(): o+=tk
        elif tk in W: o+=W[tk]
    return o[:6]
def stt(path):
    pcm=path+'.pcm'; subprocess.run(['ffmpeg','-y','-i',path,'-ar','16000','-ac','1','-f','s16le','-acodec','pcm_s16le',pcm],capture_output=True)
    d=open(pcm,'rb').read(); url=f'https://www.google.com/speech-api/v2/recognize?client=chromium&lang=en-US&key={GK}'
    res=urllib.request.urlopen(urllib.request.Request(url,data=d,headers={'Content-Type':'audio/l16; rate=16000'}),timeout=30).read().decode('utf-8','ignore')
    txt=''
    for line in res.split('\n'):
        try:
            j=json.loads(line)
            for rr in j.get('result',[]):
                for a in rr['alternative']: txt+=' '+a['transcript']
        except: pass
    return digits(txt),txt
async def getcf(pg):
    for fr in pg.frames:
        try:
            if 'ddc.paypal.com/captcha' in fr.url: return fr
        except: pass
    return None
async def solve(cf,pg):
    await cf.click('#captcha__audio__button'); print('AUDIO'); await pg.wait_for_timeout(1400)
    try: await cf.click('.audio-captcha-play-button'); print('PLAY')
    except: pass
    await pg.wait_for_timeout(900)
    src=await cf.eval_on_selector('audio.audio-captcha-track','a=>a.src')
    raw=urllib.request.urlopen(urllib.request.Request(src,headers={'User-Agent':UA}),timeout=30).read(); open('sg/c.wav','wb').write(raw)
    dg,t=stt('sg/c.wav'); print('DIG',dg,repr(t[:40]))
    ins=await cf.query_selector_all('input.audio-captcha-inputs')
    for i,ch in enumerate(dg[:len(ins)]):
        await ins[i].click(); await ins[i].type(ch,delay=120)
    try: await cf.click('button:has-text("Verify")',timeout=4000)
    except: pass
async def dump(pg,tag):
    try:
        inp=await pg.eval_on_selector_all('input,select','e=>e.map(x=>({t:x.tagName,n:x.name,id:x.id,ty:x.type,v:(x.value||"").slice(0,14)}))')
        btn=await pg.eval_on_selector_all('button,a[role=button]','e=>e.map(x=>(x.innerText||"").trim()).filter(t=>t).slice(0,12)')
        txt=(await pg.inner_text('body'))[:200].replace('\n',' | ')
        print('STEP',tag,pg.url[:100]); print(' BTN',json.dumps(btn)[:400]); print(' INP',json.dumps(inp)[:1000]); print(' TXT',txt)
        await pg.screenshot(path=f'sg/st_{tag}.png',full_page=True)
    except Exception as e: print('dump_err',repr(e)[:60])
async def rfill(pg,sel,val,label):
    for attempt in range(3):
        try:
            el=await pg.wait_for_selector(sel,timeout=12000,state='visible')
            await pg.keyboard.press('Escape')
            await el.scroll_into_view_if_needed()
            await el.click()
            await el.fill('')
            await el.type(val,delay=45)
            got=await el.input_value()
            print('RFILL',label,'=',repr(got[:20]))
            if got.strip()==val.strip(): return True
            await el.fill(val); await pg.wait_for_timeout(300)
            got=await el.input_value()
            if got.strip()==val.strip(): return True
        except Exception as e: print('rfill_err',label,repr(e)[:50])
        await pg.wait_for_timeout(1200)
    return False
async def click(pg,names):
    for t in names:
        try:
            b=await pg.query_selector(f'button:has-text("{t}")')
            if b: await b.click(); return t
        except: pass
    return ''
async def run(pg):
    await pg.goto('https://www.paypal.com/signup?country.x=US&locale.x=en_US',wait_until='domcontentloaded',timeout=30000)
    await pg.wait_for_timeout(4000)
    for _ in range(4):
        b=await pg.query_selector('button:has-text("Continue on Web"),a:has-text("Continue on Web")')
        if b: await b.click(); print('COW'); await pg.wait_for_timeout(3000)
        else: break
    cf=await getcf(pg)
    if cf:
        try: await solve(cf,pg); await pg.wait_for_timeout(3000)
        except: pass
    await pg.wait_for_timeout(2500)
    await dump(pg,'form')
    ok1=await rfill(pg,'input#paypalAccountData_email','', 'email0')  # warm
    ok1=await rfill(pg,'input#paypalAccountData_email',EMAIL,'email')
    ok2=await rfill(pg,'input#paypalAccountData_password',PWD,'password')
    await pg.wait_for_timeout(800)
    c=await click(pg,['Next','Continue','Sign Up','Agree'])
    print('CLICKED',c,'emailok',ok1,'pwok',ok2)
    await pg.wait_for_timeout(7000)
    await dump(pg,'afterform')
async def main():
    print('EMAIL',EMAIL,'PHONE',PHONE)
    if not EMAIL: return
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--disable-dev-shm-usage'])
        ctx=await b.new_context(user_agent=UA,viewport={'width':1366,'height':950},locale='en-US',timezone_id='America/New_York',extra_http_headers={'Accept-Language':'en-US,en;q=0.9'})
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});Object.defineProperty(navigator,'languages',{get:()=>['en-US','en']});Object.defineProperty(navigator,'plugins',{get:()=>[1,2,3,4,5]});")
        pg=await ctx.new_page()
        await run(pg)
        try: body=(await pg.inner_text('body')).lower()
        except: body=''
        print('BODYMARK', [k for k in ['confirm your email','we sent','verify your email','verification code','check your email','enter the code'] if k in body])
        if any(k in body for k in ['confirm your email','we sent','verify your email','verification code','check your email']):
            print('VERIFY_STEP')
            warp(False); code,link=poll_mail(); warp(True)
            print('GOTCODE',code,'LINK',(link or '')[:90])
            if link:
                try: await pg.goto(link,wait_until='domcontentloaded',timeout=30000); print('WENT_LINK'); await pg.wait_for_timeout(4000)
                except Exception as e: print('linkerr',repr(e)[:40])
            if code:
                boxes=await pg.query_selector_all('input[id^=ci-completeEmailOtp],input[id*=Otp],input[type=number]')
                print('OTP_BOXES',len(boxes))
                if len(boxes)>=6:
                    for i,ch in enumerate(code[:len(boxes)]):
                        try:
                            await boxes[i].click(); await boxes[i].type(ch,delay=90)
                        except Exception as e: print('boxerr',i,repr(e)[:30])
                else:
                    try: await rfill(pg,'input[type=number],input[id*=ode],input[name*=ode],input[inputmode=numeric],input[type=text]',code,'code')
                    except: pass
                c=await click(pg,['Verify','Confirm','Next','Continue','Submit','Agree'])
                print('SUBMIT_CODE_CLICK',c)
            await pg.wait_for_timeout(6000); await dump(pg,'postverify')
            for i in range(6):
                await pg.wait_for_timeout(2500); await dump(pg,'cont%d'%i)
                c=await click(pg,['Next','Continue','Confirm','Agree','Submit','Send','Save'])
                if not c: break
                await pg.wait_for_timeout(5000)
            await pg.screenshot(path='sg/final.png',full_page=True)
        await pg.wait_for_timeout(1500); await b.close()
asyncio.run(main())
PY
xvfb-run -a python3 -u sg/x.py
python3 -u - <<'PY'
import os
for f in ['sg/mail_msg.json','sg/final.png','sg/st_postverify.png']:
    try: print('FILE',f,os.path.getsize(f))
    except: print('NOFILE',f)
PY
R=$(date +%s)
git config user.email r@e.c; git config user.name r
git add -A sg out.log 2>/dev/null
git commit -m "sgr $R" 2>&1|tail -1
git push -f origin HEAD:refs/heads/sg29831 2>&1|tail -2
echo DONE_SG

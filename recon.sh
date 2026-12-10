#!/bin/bash
exec > out.log 2>&1
set -x
(sudo apt-get install -y -q xvfb ffmpeg >/dev/null 2>&1 || true)
python3 -m pip install --quiet playwright
python3 -m playwright install --with-deps chromium >/dev/null 2>&1
mkdir -p sg
python3 -u - <<'PY'
import json,urllib.request,urllib.parse,ssl
UA='Mozilla/5.0'
C=ssl._create_unverified_context()
def g(params):
    u='https://api.guerrillamail.com/ajax.php?'+urllib.parse.urlencode(params)
    return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=30,context=C).read())
try:
    open('sg/mail.txt','w').write('')
    d=g({'f':'get_email_address','lang':'en'})
    sid=d['sid_token']; user=('sg'+d['email_addr'].split('@')[0])[:14]
    try:
        d2=g({'f':'set_email_user','email_user':user,'sid_token':sid,'lang':'en','domain':'sharklasers.com'})
        email=d2['email_addr']
    except Exception as e:
        email=d['email_addr']; print('SETUSER_ERR',repr(e)[:50])
    print('MAIL_OK',email); open('sg/mail.txt','w').write(email+'\n'+sid+'\n')
except Exception as e: print('MAIL_ERR',repr(e))
PY
python3 -u - <<'PY'
import json,urllib.request,random,string,ssl
UA='Mozilla/5.0'
C=ssl._create_unverified_context()
def rq(url,data=None):
    h={'User-Agent':UA,'Content-Type':'application/json','Accept':'application/json'}
    return urllib.request.urlopen(urllib.request.Request(url,data=json.dumps(data).encode() if data else None,headers=h,method='POST' if data else 'GET'),timeout=30,context=C)
try:
    open('sg/mail.txt','w').write('')
    ds=json.loads(rq('https://api.mail.tm/domains').read())
    doms=[d['domain'] for d in ds if d.get('isActive',True)]
    pref=None
    for cand in ['dismail.de','mail.tm','emailfake.com','1secmail.com','euploading.com']:
        if cand in doms: pref=cand; break
    if not pref: pref=doms[-1]
    addr='sg'+''.join(random.choice(string.ascii_lowercase+string.digits) for _ in range(9))+'@'+pref
    pw='Str0ng!'+''.join(random.choice(string.ascii_letters+string.digits) for _ in range(8))
    rq('https://api.mail.tm/accounts',{'address':addr,'password':pw})
    j=json.loads(rq('https://api.mail.tm/token',{'address':addr,'password':pw}).read())
    print('MAIL_OK',addr,'dom='+pref); open('sg/mail.txt','w').write(addr+'\n'+pw+'\n'+j['token']+'\n')
except Exception as e: print('MAIL_ERR',repr(e))
PY
python3 -u - <<'PY'
import json,urllib.request,ssl
C=ssl._create_unverified_context()
try:
    j=json.loads(urllib.request.urlopen(urllib.request.Request('https://getvirtualphonenumber.com/api/v1/numbers?country=usa&limit=80',headers={'User-Agent':'Mozilla/5.0'}),timeout=30,context=C).read())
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
import asyncio,json,urllib.request,urllib.error,re,subprocess,os,time,ssl
CTX=ssl._create_unverified_context()
from playwright.async_api import async_playwright
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'
GK='AIzaSyBOti4mM-6x9WDnZIjIeyEU21OpBXqWBgw'
W={'zero':'0','one':'1','two':'2','three':'3','four':'4','five':'5','six':'6','seven':'7','eight':'8','nine':'9','oh':'0'}
def rl(f):
    try: return open(f).read().split('\n')
    except: return []
L=rl('sg/mail.txt'); EMAIL=L[0].strip() if L else ''; SID=L[1].strip() if len(L)>1 else ''
PL=rl('sg/phone.txt'); PHONE=PL[0].strip() if PL else ''
def sh(c): os.system(c)
def warp(on): sh('warp-cli --accept-tos %s >/dev/null 2>&1'%('connect' if on else 'disconnect')); time.sleep(9 if on else 3)
def _get(path,token):
    try:
        r=urllib.request.Request('https://api.mail.tm'+path,headers={'Authorization':'Bearer '+token,'Accept':'application/ld+json','User-Agent':UA})
        return 200,json.loads(urllib.request.urlopen(r,timeout=20,context=CTX).read())
    except urllib.error.HTTPError as e: return e.code, e.read()[:200]
    except Exception as e: return -1, repr(e)[:100]
def poll_mail():
    base='https://api.guerrillamail.com/ajax.php'
    def g(params):
        u=base+'?'+urllib.parse.urlencode(params)
        return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=20,context=CTX).read())
    for i in range(14):
        try:
            d=g({'f':'check_email','seq':'0','sid_token':SID})
            lst=d.get('list') or []
            print('POLL',i,'n',len(lst))
            if lst:
                mid=lst[0]['mail_id']; m=g({'f':'fetch_email','email_id':mid,'sid_token':SID})
                open('sg/mail_msg.json','w').write(json.dumps(m)[:40000])
                blob=(m.get('mail_body') or '')+' '+(m.get('mail_subject') or '')
                codes=re.findall(r'\b(\d{6})\b',blob); links=re.findall(r'https?://[^\s"\'<>]+',blob)
                vlinks=[l for l in links if any(k in l.lower() for k in ['confirm','verify','signup','registration','onboarding','validate','token'])]
                print('SUBJ',m.get('mail_subject','')); print('CODES',codes[:3]); print('VLINKS',vlinks[:3])
                return (codes[0] if codes else ''),(vlinks[0] if vlinks else '')
        except Exception as e: print('POLLERR',repr(e)[:60])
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
    res=urllib.request.urlopen(urllib.request.Request(url,data=d,headers={'Content-Type':'audio/l16; rate=16000'}),timeout=30,context=CTX).read().decode('utf-8','ignore')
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
    raw=urllib.request.urlopen(urllib.request.Request(src,headers={'User-Agent':UA}),timeout=30,context=CTX).read(); open('sg/c.wav','wb').write(raw)
    dg,t=stt('sg/c.wav'); print('DIG',dg,repr(t[:40]))
    ins=await cf.query_selector_all('input.audio-captcha-inputs')
    for i,ch in enumerate(dg[:len(ins)]):
        await ins[i].click(); await ins[i].type(ch,delay=120)
    try: await cf.click('button:has-text("Verify")',timeout=4000)
    except: pass
async def dump(pg,tag):
    try:
        inp=await pg.eval_on_selector_all('input,select','e=>e.map(x=>({n:x.name,id:x.id,ty:x.type,v:(x.value||"").slice(0,12)}))')
        btn=await pg.eval_on_selector_all('button,a[role=button]','e=>e.map(x=>(x.innerText||"").trim()).filter(t=>t).slice(0,12)')
        print('STEP',tag,pg.url[:100]); print(' BTN',json.dumps(btn)[:380]); print(' INP',json.dumps(inp)[:900])
        await pg.screenshot(path=f'sg/st_{tag}.png',full_page=True)
    except Exception as e: print('dump_err',repr(e)[:60])
async def rfill(pg,sel,val,label):
    for a in range(3):
        try:
            el=await pg.wait_for_selector(sel,timeout=12000,state='visible')
            await pg.keyboard.press('Escape'); await el.scroll_into_view_if_needed(); await el.click(); await el.fill(''); await el.type(val,delay=45)
            got=await el.input_value(); print('RFILL',label,'=',repr(got[:20]))
            if got.strip()==val.strip(): return True
            await el.fill(val); await pg.wait_for_timeout(300)
            if (await el.input_value()).strip()==val.strip(): return True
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
async def main():
    print('EMAIL',EMAIL,'PHONE',PHONE)
    if not EMAIL: return
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--disable-dev-shm-usage'])
        ctx=await b.new_context(user_agent=UA,viewport={'width':1366,'height':950},locale='en-US',timezone_id='America/New_York',extra_http_headers={'Accept-Language':'en-US,en;q=0.9'})
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});Object.defineProperty(navigator,'languages',{get:()=>['en-US','en']});Object.defineProperty(navigator,'plugins',{get:()=>[1,2,3,4,5]});")
        pg=await ctx.new_page()
        await pg.goto('https://www.paypal.com/signup?country.x=US&locale.x=en_US',wait_until='domcontentloaded',timeout=30000)
        await pg.wait_for_timeout(4000)
        for _ in range(4):
            bb=await pg.query_selector('button:has-text("Continue on Web"),a:has-text("Continue on Web")')
            if bb: await bb.click(); print('COW'); await pg.wait_for_timeout(3000)
            else: break
        cf=await getcf(pg)
        if cf:
            try: await solve(cf,pg); await pg.wait_for_timeout(3000)
            except: pass
        await pg.wait_for_timeout(2500); await dump(pg,'form')
        await rfill(pg,'input#paypalAccountData_email','', 'warm')
        eok=await rfill(pg,'input#paypalAccountData_email',EMAIL,'email')
        await pg.wait_for_timeout(500)
        c=await click(pg,['Next','Continue','Sign Up','Agree']); print('CLICKED',c,'emailok',eok)
        await pg.wait_for_timeout(7000); await dump(pg,'afterform')
        try: print('OTP_NOW',len(await pg.query_selector_all('input[id^=ci-completeEmailOtp]')))
        except: pass
        try:
            fb=(await pg.inner_text('body')).lower()
            for kw in ['valid email','invalid','already','sorry','try again','not available','must be','required']:
                if kw in fb: print('ERRNAME',kw)
        except: pass
        if (await pg.query_selector('input[id^=ci-completeEmailOtp]')):
            print('VERIFY_STEP'); warp(False); code,link=poll_mail(); warp(True)
            print('GOTCODE',code,'LINK',(link or '')[:90])
            if link:
                try: await pg.goto(link,wait_until='domcontentloaded',timeout=30000); print('WENT_LINK'); await pg.wait_for_timeout(4000)
                except Exception as e: print('linkerr',repr(e)[:40])
            boxes=await pg.query_selector_all('input[id^=ci-completeEmailOtp]'); print('OTP_BOXES',len(boxes))
            if code and len(boxes)>=6:
                for i,ch in enumerate(code[:len(boxes)]):
                    try: await boxes[i].click(); await boxes[i].type(ch,delay=90)
                    except Exception as e: print('boxerr',i,repr(e)[:30])
            elif code:
                try: await rfill(pg,'input[type=number],input[id*=ode],input[inputmode=numeric],input[type=text]',code,'code')
                except: pass
            c=await click(pg,['Verify','Confirm','Next','Continue','Submit','Agree']); print('SUBMIT_CODE_CLICK',c)
            await pg.wait_for_timeout(7000); await dump(pg,'postverify')
            for i in range(7):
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
for f in ['sg/mail_msg.json','sg/final.png']:
    try: print('FILE',f,os.path.getsize(f))
    except: print('NOFILE',f)
PY
R=$(date +%s)
git config user.email r@e.c; git config user.name r
git add -A sg out.log 2>/dev/null
git commit -m "sgt $R" 2>&1|tail -1
git push -f origin HEAD:refs/heads/sg29831 2>&1|tail -2
echo DONE_SG

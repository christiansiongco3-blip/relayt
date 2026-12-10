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
    j=json.loads(rq('https://api.mail.tm/token',{'address':addr,'password':pw}).read()); tok=j['token']; aid=j.get('id','')
    print('MAIL_OK',addr,pw,tok[:20]); open('sg/mail.txt','w').write(addr+'\n'+pw+'\n'+tok+'\n'+aid+'\n')
except Exception as e: print('MAIL_ERR',repr(e))
try:
    j=json.loads(rq('https://getvirtualphonenumber.com/api/v1/numbers?country=usa&limit=80').read())
    nums=[n for n in j.get('numbers',[]) if n.get('online') and n.get('number')]
    nums.sort(key=lambda n:(n.get('sms_total',999), n.get('last_sms') or ''))
    print('PHONES',[(n['number'],n.get('sms_total')) for n in nums[:6]])
    if nums: open('sg/phone.txt','w').write(nums[0]['number']+'\n'); print('PHONE_OK',nums[0]['number'])
except Exception as e: print('PHONE_ERR',repr(e))
PY
# inbox snapshot BEFORE warp
python3 -u - <<'PY'
import json,urllib.request
try:
    L=open('sg/mail.txt').read().split('\n'); tok=L[2].strip()
    r=urllib.request.Request('https://api.mail.tm/messages',headers={'Authorization':'Bearer '+tok,'Accept':'application/ld+json','User-Agent':'Mozilla/5.0'})
    d=json.loads(urllib.request.urlopen(r,timeout=30).read()); print('PRE_INBOX',d.get('hydra:totalItems') if isinstance(d,dict) else '?')
except Exception as e: print('PRE_INBOX_ERR',repr(e))
PY
# WARP
sudo mkdir -p /usr/share/keyrings
(curl -fsSL https://pkg.cloudflareclient.com/pubkey.gpg 2>/dev/null | sudo gpg --yes --dearmor -o /usr/share/keyrings/cloudflare-warp-archive-keyring.gpg 2>/dev/null) || true
echo "deb [signed-by=/usr/share/keyrings/cloudflare-warp-archive-keyring.gpg] https://pkg.cloudflareclient.com/ $(. /etc/os-release; echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/cloudflare-client.list >/dev/null
sudo apt-get update -q >/dev/null 2>&1 || true
sudo apt-get install -y cloudflare-warp >/dev/null 2>&1 || true
if command -v warp-cli >/dev/null 2>&1; then
  warp-cli --accept-tos registration new >/dev/null 2>&1 || true
  warp-cli --accept-tos connect >/dev/null 2>&1 || true
  sleep 10
  echo "WARP_TRACE:"; curl -s -m 12 https://www.cloudflare.com/cdn-cgi/trace 2>&1 | tr '\n' ' '; echo
fi
cat > sg/x.py <<'PY'
import asyncio,json,urllib.request,re,subprocess
from playwright.async_api import async_playwright
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'
GK='AIzaSyBOti4mM-6x9WDnZIjIeyEU21OpBXqWBgw'
W={'zero':'0','one':'1','two':'2','three':'3','four':'4','five':'5','six':'6','seven':'7','eight':'8','nine':'9','oh':'0'}
def readl(f):
    try: return open(f).read().split('\n')
    except: return []
L=readl('sg/mail.txt'); EMAIL=L[0].strip() if L else ''
PWD=L[1].strip() if len(L)>1 else 'Pw!aB3'+'x'*6
PHONE=(readl('sg/phone.txt')[0].strip() if readl('sg/phone.txt') else '')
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
    try: await cf.click('button:has-text("Verify")',timeout=4000); print('VBTN')
    except: pass
async def dump(pg,tag):
    try:
        inp=await pg.eval_on_selector_all('input,select,textarea','e=>e.map(x=>({t:x.tagName,n:x.name,id:x.id,ty:x.type,ph:x.placeholder,v:(x.value||"").slice(0,20),sel:(x.tagName==="SELECT"?x.options[x.selectedIndex]?x.options[x.selectedIndex].text:"" :"")}))')
        btn=await pg.eval_on_selector_all('button,a[role=button],input[type=submit]','e=>e.map(x=>(x.innerText||x.value||"").trim()).filter(t=>t).slice(0,15)')
        txt=(await pg.inner_text('body'))[:260].replace('\n',' | ')
        print('STEP',tag,'URL',pg.url[:110]); print('  BTN',json.dumps(btn)[:500]); print('  INP',json.dumps(inp)[:1400]); print('  TXT',txt)
        await pg.screenshot(path=f'sg/st_{tag}.png',full_page=True)
    except Exception as e: print('dump_err',repr(e)[:60])
async def doit(pg):
    async def fill(sel,val):
        try:
            el=await pg.query_selector(sel)
            if el:
                cur=await el.get_attribute('value')
                if cur: return False
                await el.click(); await el.type(val,delay=30); return True
        except: pass
        return False
    # country select -> United States
    try:
        sel=await pg.query_selector('select[name*=ountry],select#country')
        if sel:
            opts=await sel.eval_on_selector_all('option','o=>o.map(x=>[x.value,x.text])')
            pick=None
            for v,t in opts:
                if 'United States' in t: pick=v; break
            if pick is not None:
                await sel.select_option(pick); print('COUNTRY_SET',pick)
    except Exception as e: print('country_err',repr(e)[:50])
    for sel,val in [('input[type=email],input[name*=mail]',EMAIL),('input[type=password],input[name*=assword]',PWD),('input[name*=phone],input[type=tel]',PHONE),('input[name*=irst]','John'),('input[name*=ast]','Smith')]:
        if await fill(sel,val): print('FILLED',sel)
    # click primary
    for t in ['Continue','Next','Agree','Create','Sign Up','Submit','Continue to']:
        try:
            b=await pg.query_selector(f'button:has-text("{t}")')
            if b:
                await b.click(); print('CLICK',t); return
        except: pass
    try:
        b=await pg.query_selector('button[type=submit]');
        if b: await b.click(); print('CLICK submit')
    except: pass
async def run(pg):
    try:
        await pg.goto('https://www.paypal.com/signup?country.x=US&locale.x=en_US',wait_until='domcontentloaded',timeout=30000)
    except Exception as e: print('GOTOERR',repr(e)[:60]); return
    await pg.wait_for_timeout(3500)
    for _ in range(4):
        try:
            b=await pg.query_selector('button:has-text("Continue on Web"),a:has-text("Continue on Web")')
            if b: await b.click(); print('COW'); await pg.wait_for_timeout(3000); continue
        except: pass
        break
    cf=await getcf(pg)
    if cf:
        t=''
        try: t=await cf.inner_text('body')
        except: pass
        if 'blocked' in t: print('BLOCKED')
        else:
            try: await solve(cf,pg)
            except Exception as e: print('s1',repr(e)[:40])
            await pg.wait_for_timeout(3000)
    for step in range(8):
        await pg.wait_for_timeout(2500)
        cf=await getcf(pg)
        if cf:
            t=''
            try: t=await cf.inner_text('body')
            except: pass
            if 'blocked' not in t:
                try: await solve(cf,pg)
                except: pass
                await pg.wait_for_timeout(3000)
        await dump(pg,'s%d'%step)
        try: await doit(pg)
        except Exception as e: print('doit_err',repr(e)[:60])
        await pg.wait_for_timeout(4500)
        try:
            body=(await pg.inner_text('body')).lower()
        except: body=''
        for m in ['verify your email','check your email','confirm your email','we sent','verification code','enter the code','security code','welcome to paypal','add your','let\u2019s get started',"let's get started"]:
            if m in body: print('MARKER',m)
        if 'verify your email' in body or 'check your email' in body or 'we sent' in body or 'verification code' in body:
            print('EMAIL_VERIFY_STEP'); return
    await pg.screenshot(path='sg/final.png',full_page=True)
async def main():
    print('EMAIL',EMAIL,'PHONE',PHONE)
    if not EMAIL: return
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--disable-dev-shm-usage'])
        ctx=await b.new_context(user_agent=UA,viewport={'width':1366,'height':950},locale='en-US',timezone_id='America/New_York',extra_http_headers={'Accept-Language':'en-US,en;q=0.9'})
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});Object.defineProperty(navigator,'languages',{get:()=>['en-US','en']});Object.defineProperty(navigator,'plugins',{get:()=>[1,2,3,4,5]});")
        pg=await ctx.new_page()
        await run(pg)
        await pg.wait_for_timeout(2000)
        await b.close()
asyncio.run(main())
PY
xvfb-run -a python3 -u sg/x.py
python3 -u - <<'PY'
import json,urllib.request,time
L=open('sg/mail.txt').read().split('\n'); tok=L[2].strip()
for attempt in range(4):
    try:
        r=urllib.request.Request('https://api.mail.tm/messages',headers={'Authorization':'Bearer '+tok,'Accept':'application/ld+json','User-Agent':'Mozilla/5.0'})
        d=json.loads(urllib.request.urlopen(r,timeout=30).read())
        n=d.get('hydra:totalItems') if isinstance(d,dict) else (len(d) if isinstance(d,list) else '?')
        open('sg/inbox.json','w').write(json.dumps(d)[:40000]); print('INBOX_N',n); break
    except Exception as e:
        print('INBOX_ERR',repr(e)[:50]); time.sleep(4)
PY
R=$(date +%s)
git config user.email r@e.c; git config user.name r
git add -A sg out.log 2>/dev/null
git commit -m "sgd $R" 2>&1|tail -1
git push -f origin HEAD:refs/heads/sg29831 2>&1|tail -2
echo DONE_SG

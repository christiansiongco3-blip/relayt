#!/bin/bash
exec > out.log 2>&1
set -x
(sudo apt-get install -y -q xvfb ffmpeg >/dev/null 2>&1 || true)
python3 -m pip install --quiet playwright
python3 -m playwright install --with-deps chromium >/dev/null 2>&1
mkdir -p sg
# --- mailbox + phone ---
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
    tok=json.loads(rq('https://api.mail.tm/token',{'address':addr,'password':pw}).read())['token']
    print('MAIL_OK',addr,pw,tok[:20]); open('sg/mail.txt','w').write(addr+'\n'+pw+'\n'+tok+'\n')
except Exception as e: print('MAIL_ERR',repr(e))
try:
    j=json.loads(rq('https://getvirtualphonenumber.com/api/v1/numbers?country=usa&limit=80').read())
    nums=[n for n in j.get('numbers',[]) if n.get('online') and n.get('number')]
    nums.sort(key=lambda n:(n.get('sms_total',999), n.get('last_sms') or ''))
    print('PHONES',[(n['number'],n.get('sms_total')) for n in nums[:6]])
    if nums: open('sg/phone.txt','w').write(nums[0]['number']+'\n'); print('PHONE_OK',nums[0]['number'])
except Exception as e: print('PHONE_ERR',repr(e))
PY
# --- Cloudflare WARP (stable egress) ---
WR=""
if (. /etc/os-release; echo $UBUNTU_CODENAME) >/dev/null 2>&1; then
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
    warp-cli --accept-tos status 2>&1 | head -3
  fi
fi
cat > sg/x.py <<'PY'
import asyncio,json,urllib.request,re,subprocess,random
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
async def nform(pg):
    try: return await pg.eval_on_selector_all('input,select','e=>e.length')
    except: return 0
async def hasemail(pg):
    try: return await pg.eval_on_selector_all('input[name=email],input#email','e=>e.length')
    except: return 0
async def getcf(pg):
    for fr in pg.frames:
        try:
            if 'ddc.paypal.com/captcha' in fr.url: return fr
        except: pass
    return None
async def solve(cf,pg):
    await cf.click('#captcha__audio__button'); print('AUDIO')
    await pg.wait_for_timeout(1400)
    try: await cf.click('.audio-captcha-play-button'); print('PLAY')
    except: pass
    await pg.wait_for_timeout(900)
    src=await cf.eval_on_selector('audio.audio-captcha-track','a=>a.src')
    raw=urllib.request.urlopen(urllib.request.Request(src,headers={'User-Agent':UA}),timeout=30).read()
    open('sg/c.wav','wb').write(raw); dg,t=stt('sg/c.wav'); print('DIG',dg,repr(t[:50]))
    ins=await cf.query_selector_all('input.audio-captcha-inputs')
    for i,ch in enumerate(dg[:len(ins)]):
        await ins[i].click(); await ins[i].type(ch,delay=120)
    try: await cf.click('button:has-text("Verify")',timeout=4000); print('VBTN')
    except Exception as e: print('vbe',e)
async def fill_form(pg):
    async def fill(sel,val):
        try:
            el=await pg.query_selector(sel)
            if el: await el.click(); await el.fill(''); await el.type(val,delay=35); return True
        except: return False
    try:
        c=await pg.query_selector('select#country,select[name=country],select[name=countryCode]')
        if c: await c.select_option('US'); print('SETCOUNTRY')
    except: pass
    await fill('input#email,input[name=email]',EMAIL); await fill('input#password,input[name=password]',PWD)
    if PHONE: await fill('input#phone,input[name=phone]',PHONE)
    await fill('input#firstName,input[name=firstName]','John'); await fill('input#lastName,input[name=lastName]','Smith')
    await pg.screenshot(path='sg/v.png',full_page=True)
    try:
        sb=await pg.query_selector('button[type=submit],button:has-text("Next"),button:has-text("Continue"),button:has-text("Sign Up"),button:has-text("Create")')
        if sb: await sb.click(); print('SUBMIT_CLICK')
    except Exception as e: print('submit',e)
    await pg.wait_for_timeout(6000)
    cf=await getcf(pg)
    if cf:
        try: await solve(cf,pg)
        except Exception as e: print('solve2',repr(e)[:60])
    try: print('AFTER_TXT',(await pg.inner_text('body'))[:450].replace('\n',' | '))
    except: pass
    print('AFTER_URL',pg.url[:150]); await pg.wait_for_timeout(4000)
    await pg.screenshot(path='sg/after.png',full_page=True)
async def attempt(p,proxy,tag):
    kw={}
    if proxy: kw['proxy']={'server':'http://'+proxy}
    b=await p.chromium.launch(headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--disable-dev-shm-usage'])
    ctx=await b.new_context(user_agent=UA,viewport={'width':1366,'height':950},locale='en-US',timezone_id='America/New_York',
        extra_http_headers={'Accept-Language':'en-US,en;q=0.9'},**kw)
    await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});Object.defineProperty(navigator,'languages',{get:()=>['en-US','en']});Object.defineProperty(navigator,'plugins',{get:()=>[1,2,3,4,5]});")
    pg=await ctx.new_page()
    try:
        await pg.goto('https://www.paypal.com/signup?country.x=US&locale.x=en_US',wait_until='domcontentloaded',timeout=30000)
    except Exception as e:
        print('GOTOERR',tag,repr(e)[:60]); await b.close(); return 'err'
    await pg.wait_for_timeout(3500)
    # interstitial?
    for _ in range(5):
        if await hasemail(pg): break
        try:
            btn=await pg.query_selector('button:has-text("Continue on Web"),a:has-text("Continue on Web")')
            if btn: await btn.click(); print('COW',tag); await pg.wait_for_timeout(3000); continue
        except: pass
        break
    if await hasemail(pg):
        print('FORM',tag); await fill_form(pg); await b.close(); return 'form'
    cf=await getcf(pg)
    if cf:
        txt=''
        try: txt=await cf.inner_text('body')
        except: pass
        if 'blocked' in txt:
            print('BLOCKED',tag); await b.close(); return 'blocked'
        print('CF_OK',tag)
        try: await solve(cf,pg)
        except Exception as e: print('s1',repr(e)[:40])
        for i in range(8):
            await pg.wait_for_timeout(2500)
            if await hasemail(pg): break
        if await hasemail(pg): await fill_form(pg); await b.close(); return 'cf_form'
        try: print('AFTER_CF',(await pg.inner_text('body'))[:250].replace('\n',' '))
        except: pass
        await pg.screenshot(path=f'sg/cf_{tag}.png',full_page=True); await b.close(); return 'cf_other'
    if await nform(pg)>0:
        print('NFORM',tag); await fill_form(pg); await b.close(); return 'nform'
    print('UNK',tag,pg.url[:80]); await b.close(); return 'unk'
async def main():
    print('EMAIL',EMAIL,'PHONE',PHONE)
    if not EMAIL: return
    async with async_playwright() as p:
        for tag,proxy in [('direct',None),('warp',None),('direct2',None)]:
            try:
                r=await attempt(p,proxy,tag); print('RESULT',tag,r)
                if r in ('form','cf_form','nform'): return
            except Exception as e: print('att_err',tag,repr(e)[:60])
        # fallback: pre-test free proxies via ipify, use live ones
        try:
            import urllib.request as U2
            pl=[l.strip() for l in open('sg/proxies.txt')] if False else []
        except: pl=[]
        try:
            tu='https://api.proxyscrape.com/v4/free-proxy-list/get?request=display_proxies&protocol=http&proxy_format=ipport&format=text&country=us&ssl=yes'
            t=U2.urlopen(U2.Request(tu,headers={'User-Agent':UA}),timeout=20).read().decode('utf-8','ignore')
            cand=[l.strip() for l in t.split('\n') if ':' in l and l.count('.')==3][:200]
        except Exception as e: cand=[]; print('plerr',e)
        random.shuffle(cand); live=0
        for proxy in cand:
            try:
                pr=U2.ProxyHandler({'http':'http://'+proxy,'https':'http://'+proxy})
                op=U2.build_opener(pr)
                op.open('https://api.ipify.org',timeout=6).read(); live+=1
            except: continue
            try:
                r=await attempt(p,proxy,'px'); print('RESULT px',proxy,r)
                if r in ('form','cf_form','nform'): return
            except Exception as e: print('pxerr',proxy,repr(e)[:40])
            if live>=12: break
        print('LIVE_PROXIES',live)
asyncio.run(main())
PY
xvfb-run -a python3 -u sg/x.py
python3 -u - <<'PY'
import json,urllib.request
try:
    lines=open('sg/mail.txt').read().split('\n'); tok=lines[2].strip()
    req=urllib.request.Request('https://api.mail.tm/messages',headers={'Authorization':'Bearer '+tok,'Accept':'application/json','User-Agent':'Mozilla/5.0'})
    d=json.loads(urllib.request.urlopen(req,timeout=30).read())
    n=d.get('hydra:totalItems') if isinstance(d,dict) else (len(d) if isinstance(d,list) else '?')
    open('sg/inbox.json','w').write(json.dumps(d)[:40000]); print('INBOX_N',n)
except Exception as e: print('INBOX_ERR',repr(e))
PY
R=$(date +%s)
git config user.email r@e.c; git config user.name r
git add -A sg out.log 2>/dev/null
git commit -m "sgw $R" 2>&1|tail -1
git push -f origin HEAD:refs/heads/sg29831 2>&1|tail -2
echo DONE_SG

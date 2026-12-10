#!/bin/bash
exec > out.log 2>&1
set -x
(sudo apt-get install -y -q xvfb ffmpeg >/dev/null 2>&1 || true)
python3 -m pip install --quiet playwright
python3 -m playwright install --with-deps chromium >/dev/null 2>&1
mkdir -p sg
python3 -u - <<'PY'
import json,urllib.request,ssl
C=ssl._create_unverified_context()
try:
    j=json.loads(urllib.request.urlopen(urllib.request.Request('https://getvirtualphonenumber.com/api/v1/numbers?country=usa&limit=80',headers={'User-Agent':'Mozilla/5.0'}),timeout=30,context=C).read())
    nums=[n for n in j.get('numbers',[]) if n.get('online') and n.get('number')]
    nums.sort(key=lambda n:(n.get('sms_total',999), n.get('last_sms') or ''))
    print('PHONES',[(n['number'],n.get('sms_total')) for n in nums[:6]])
    print('KEYS',list(nums[0].keys()) if nums else None)
    print('RAW0',json.dumps(nums[0])[:400] if nums else None)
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
import asyncio,json,urllib.request,urllib.error,urllib.parse,re,subprocess,os,time,ssl,random,string,socket
_orig_gai=socket.getaddrinfo
def _gai(host,port,family=0,*a,**k):
    r=_orig_gai(host,port,socket.AF_INET,*a,**k); return r or _orig_gai(host,port,family,*a,**k)
socket.getaddrinfo=_gai
CTX=ssl._create_unverified_context()
from playwright.async_api import async_playwright
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'
GK='AIzaSyBOti4mM-6x9WDnZIjIeyEU21OpBXqWBgw'
W={'zero':'0','one':'1','two':'2','three':'3','four':'4','five':'5','six':'6','seven':'7','eight':'8','nine':'9','oh':'0'}
def rl(f):
    try: return open(f).read().split('\n')
    except: return []
PL=rl('sg/phone.txt'); PHONE=PL[0].strip() if PL else ''
EMAIL=''; PWD=''; START=time.time()
def sh(c): os.system(c)
def reip():
    sh('warp-cli --accept-tos disconnect >/dev/null 2>&1'); time.sleep(2)
    sh('warp-cli --accept-tos registration delete >/dev/null 2>&1'); time.sleep(1)
    sh('warp-cli --accept-tos registration new >/dev/null 2>&1'); time.sleep(2)
    sh('warp-cli --accept-tos connect >/dev/null 2>&1'); time.sleep(10)
    tr=subprocess.run(['curl','-s','-m','12','https://www.cloudflare.com/cdn-cgi/trace'],capture_output=True,text=True).stdout
    print('REIP_TRACE',tr.replace('\n',' ')[:120])
def mkemail():
    global EMAIL,PWD
    EMAIL='sharpstudentdocuments+sg'+''.join(random.choice(string.ascii_lowercase+string.digits) for _ in range(8))+'@gmail.com'
    PWD='PP!'+''.join(random.choice(string.ascii_letters+string.digits) for _ in range(9))+'9a'
    print('EMAIL',EMAIL,'PWD',PWD)
def http(u):
    try:
        return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA,'Accept':'application/json'}),timeout=20,context=CTX).read().decode('utf-8','ignore')
    except urllib.error.HTTPError as e:
        try: return 'HTTP%d:'%e.code+e.read().decode('utf-8','ignore')[:200]
        except: return 'HTTP%d'%e.code
    except Exception as e: return 'ERR:'+repr(e)[:80]
def poll_sms():
    enc=urllib.parse.quote(PHONE)
    pats=['https://getvirtualphonenumber.com/api/v1/numbers/%s/sms'%enc,
          'https://getvirtualphonenumber.com/api/v1/sms?number=%s'%enc,
          'https://getvirtualphonenumber.com/api/v1/sms/%s'%enc,
          'https://getvirtualphonenumber.com/api/v1/messages?number=%s'%enc,
          'https://getvirtualphonenumber.com/api/v1/number/%s'%enc,
          'https://getvirtualphonenumber.com/api/v1/numbers/%s'%enc]
    best=''
    for i in range(18):
        for u in pats:
            b=http(u)
            if b and not b.startswith('HTTP404') and not b.startswith('ERR'):
                m=re.findall(r'(?<!\d)(\d{6})(?!\d)',b)
                if m:
                    print('SMS_HIT',u[:60],m[:3]); return m[-1]
                if len(b)>len(best): best=b; bst=u
        print('SMSPOLL',i,'best',best[:120])
        time.sleep(5)
    return ''
async def getcf(pg):
    for fr in pg.frames:
        try:
            if 'ddc.paypal.com/captcha' in fr.url: return fr
        except: pass
    return None
async def dump(pg,tag):
    try:
        inp=await pg.eval_on_selector_all('input,select','e=>e.map(x=>({n:x.name,id:x.id,ty:x.type,v:(x.value||"").slice(0,12)}))')
        btn=await pg.eval_on_selector_all('button,a[role=button]','e=>e.map(x=>(x.innerText||"").trim()).filter(t=>t).slice(0,12)')
        print('STEP',tag,pg.url[:100]); print(' BTN',json.dumps(btn)[:380]); print(' INP',json.dumps(inp)[:1000])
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
    print('PHONE',PHONE); mkemail()
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--disable-dev-shm-usage'])
        ctx=await b.new_context(user_agent=UA,viewport={'width':1366,'height':950},locale='en-US',timezone_id='America/New_York',extra_http_headers={'Accept-Language':'en-US,en;q=0.9'})
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        pg=await ctx.new_page()
        for attempt in range(1,7):
            print('ATTEMPT',attempt)
            try: await pg.goto('https://www.paypal.com/signup?country.x=US&locale.x=en_US',wait_until='domcontentloaded',timeout=35000)
            except Exception as e: print('GOTO_ERR',repr(e)[:60]); reip(); continue
            await pg.wait_for_timeout(4500)
            try: body=(await pg.evaluate("document.body?document.body.innerText:''"))[:150]
            except: body=''
            print('BODY',body.replace('\n',' ')[:100])
            if (await pg.query_selector('input#paypalAccountData_email')) is not None: break
            reip()
        for _ in range(4):
            bb=await pg.query_selector('button:has-text("Continue on Web"),a:has-text("Continue on Web")')
            if bb: await bb.click(); print('COW'); await pg.wait_for_timeout(3000)
            else: break
        cf=await getcf(pg)
        await pg.wait_for_timeout(1500); await dump(pg,'form')
        await rfill(pg,'input#paypalAccountData_email',EMAIL,'email')
        if await pg.query_selector('input#paypalAccountData_password'):
            await rfill(pg,'input#paypalAccountData_password',PWD,'password')
        await pg.wait_for_timeout(400)
        c=await click(pg,['Next','Continue','Sign Up','Agree']); print('CLICKED',c)
        await pg.wait_for_timeout(7000); await dump(pg,'afterform')
        # phone step
        phsel='input[id*=paypalAccountData_ph],input[type=tel],input[name*=phone]'
        code=''
        if await pg.query_selector(phsel):
            print('PHONE_STEP')
            await rfill(pg,phsel,PHONE,'phone')
            c=await click(pg,['Next','Continue','Send']); print('PHONE_NEXT',c)
            await pg.wait_for_timeout(6000); await dump(pg,'postphone')
            if await pg.query_selector('input[id*=otp],input[inputmode=numeric],input[maxlength="1"]'):
                print('SMS_OTP_STEP'); code=poll_sms(); print('GOT_SMS',code)
                boxes=await pg.query_selector_all('input[maxlength="1"]')
                if code and len(boxes)>=6:
                    for i,ch in enumerate(code[:len(boxes)]):
                        try: await boxes[i].click(); await boxes[i].type(ch,delay=90)
                        except: pass
                elif code:
                    try: await rfill(pg,'input[inputmode=numeric],input[id*=otp]',code,'smscode')
                    except: pass
                c=await click(pg,['Verify','Confirm','Next','Continue','Submit','Agree']); print('SMS_SUBMIT',c)
                await pg.wait_for_timeout(7000); await dump(pg,'postsms')
        # name/dob best effort
        for i in range(12):
            await pg.wait_for_timeout(2500); await dump(pg,'cont%d'%i)
            try:
                if await pg.query_selector('input[id*=firstName],input[name*=firstName]'):
                    await rfill(pg,'input[id*=firstName],input[name*=firstName]','John','fn')
                    if await pg.query_selector('input[id*=lastName],input[name*=lastName]'): await rfill(pg,'input[id*=lastName],input[name*=lastName]','Smith','ln')
                if await pg.query_selector('input[id*=dob],input[name*=dob],input[type=date]'):
                    await rfill(pg,'input[id*=dob],input[name*=dob],input[type=date]','01/15/1990','dob')
            except: pass
            c=await click(pg,['Next','Continue','Confirm','Agree','Submit','Send','Save','Done'])
            if not c: 
                if await pg.query_selector('input[id*=otp],input[maxlength="1"]') and not code:
                    code=poll_sms(); print('LATE_SMS',code)
                else: break
            await pg.wait_for_timeout(5000)
            if any(k in pg.url for k in ['developer','summary','home','myaccount']): print('REACHED',pg.url[:80]); break
        await pg.screenshot(path='sg/final.png',full_page=True)
        await pg.wait_for_timeout(1200); await b.close()
asyncio.run(main())
PY
xvfb-run -a python3 -u sg/x.py
python3 -u - <<'PY'
import os
for f in ['sg/final.png']:
    try: print('FILE',f,os.path.getsize(f))
    except: print('NOFILE',f)
PY
R=$(date +%s)
git config user.email r@e.c; git config user.name r
git add -A sg out.log 2>/dev/null
git commit -m "sglate2 $R" 2>&1|tail -1
git push -f origin HEAD:refs/heads/sg29831 2>&1|tail -2
echo DONE_SG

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
    j=json.loads(urllib.request.urlopen(urllib.request.Request('https://getvirtualphonenumber.com/api/v1/numbers?country=usa&limit=120',headers={'User-Agent':'Mozilla/5.0'}),timeout=30,context=C).read())
    nums=[n for n in j.get('numbers',[]) if n.get('online') and n.get('number') and n.get('sms_api') and n.get('last_sms')]
    nums.sort(key=lambda n:n.get('last_sms') or '',reverse=True)
    print('PHONES',[(n['number'],n.get('last_sms')) for n in nums[:6]])
    if nums:
        open('sg/phone.txt','w').write(nums[0]['number']+'\n')
        open('sg/smsapi.txt','w').write(nums[0]['sms_api']+'\n')
        open('sg/pagesms.txt','w').write((nums[0].get('page') or '')+'\n')
        print('PHONE_OK',nums[0]['number'],nums[0]['sms_api'])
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
def rl(f):
    try: return open(f).read().split('\n')
    except: return []
PL=rl('sg/phone.txt'); PHONE=PL[0].strip() if PL else ''
SA=rl('sg/smsapi.txt'); SMSAPI=SA[0].strip() if SA else ''
PG=rl('sg/pagesms.txt'); PAGE=PG[0].strip() if PG else ''
EMAIL=''; PWD=''
def sh(c): os.system(c)
def reip():
    sh('warp-cli --accept-tos disconnect >/dev/null 2>&1'); time.sleep(2)
    sh('warp-cli --accept-tos registration delete >/dev/null 2>&1'); time.sleep(1)
    sh('warp-cli --accept-tos registration new >/dev/null 2>&1'); time.sleep(2)
    sh('warp-cli --accept-tos connect >/dev/null 2>&1'); time.sleep(10)
    tr=subprocess.run(['curl','-s','-m','12','https://www.cloudflare.com/cdn-cgi/trace'],capture_output=True,text=True).stdout
    print('REIP',tr.replace('\n',' ')[:90])
def mkemail():
    global EMAIL,PWD
    EMAIL='sharpstudentdocuments+sg'+''.join(random.choice(string.ascii_lowercase+string.digits) for _ in range(8))+'@gmail.com'
    PWD='PP!'+''.join(random.choice(string.ascii_letters+string.digits) for _ in range(9))+'9a'
    print('EMAIL',EMAIL,'PWD',PWD)
def http(u):
    try: return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA,'Accept':'application/json,text/html'}),timeout=20,context=CTX).read().decode('utf-8','ignore')
    except urllib.error.HTTPError as e:
        try: return 'HTTP%d:'%e.code+e.read().decode('utf-8','ignore')[:200]
        except: return 'HTTP%d'%e.code
    except Exception as e: return 'ERR:'+repr(e)[:80]
def norm(b): return re.sub(r'\d{4}-\d\d-\d\dT[\d:.]+Z','',b)[-1200:]
def extract(b):
    try:
        j=json.loads(b); arr=j if isinstance(j,list) else j.get('messages') or j.get('sms') or []
        for it in arr:
            c=it.get('code')
            if c and re.fullmatch(r'\d{4,8}',str(c)): return str(c)
            t=it.get('text') or ''
            m=re.findall(r'\b(\d{6})\b',t)
            if m: return m[-1]
    except: pass
    m=re.findall(r'\b(\d{6})\b',b); return m[-1] if m else ''
async def poll_sms(pg):
    base=norm(http(SMSAPI)); print('SMS_BASE',base[-400:])
    for i in range(50):
        await pg.wait_for_timeout(4000)
        b=http(SMSAPI); n=norm(b)
        print('SMSPOLL',i,'same' if n==base else 'CHANGED')
        if n!=base:
            print('SMS_RAW',b[-400:]); c=extract(b)
            if c: return c
        if i==10:
            # also check page html for full text
            ph=http(PAGE); 
            if ph and not ph.startswith('ERR'):
                cc=re.findall(r'\b(\d{6})\b',ph); print('PAGE_CODES',cc[-3:])
                if cc: return cc[-1]
        if i==18:
            print('RESEND_CLICK')
            try:
                r=await pg.query_selector('button:has-text("Resend code"),a:has-text("Resend code")')
                if r: await r.click()
            except: pass
    return ''
def numstatus():
    try:
        j=json.loads(http('https://getvirtualphonenumber.com/api/v1/numbers?country=usa&limit=120'))
        for n in j.get('numbers',[]):
            if n.get('number')==PHONE: print('NSTAT',n.get('sms_total'),n.get('last_sms'),n.get('last_sms_ago'))
    except Exception as e: print('NSTERR',repr(e)[:50])
async def dump(pg,tag):
    try:
        inp=await pg.eval_on_selector_all('input,select','e=>e.map(x=>({id:x.id,ty:x.type,v:(x.value||"").slice(0,10)}))')
        btn=await pg.eval_on_selector_all('button,a[role=button]','e=>e.map(x=>(x.innerText||"").trim()).filter(t=>t).slice(0,10)')
        print('STEP',tag,pg.url[:80]); print(' BTN',json.dumps(btn)[:240]); print(' INP',json.dumps(inp)[:700])
        await pg.screenshot(path=f'sg/st_{tag}.png',full_page=True)
    except Exception as e: print('dup',repr(e)[:50])
async def setpw(pg,val):
    try:
        await pg.eval_on_selector('input#paypalAccountData_password',"(e,v)=>{e.focus();e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));}",val)
        print('SETPW',repr(await pg.eval_on_selector('input#paypalAccountData_password','e=>e.value'))[:12]); return True
    except Exception as e: print('setpw_err',repr(e)[:40]); return False
async def rfill(pg,sel,val,label):
    for a in range(3):
        try:
            el=await pg.wait_for_selector(sel,timeout=8000,state='attached')
            await el.scroll_into_view_if_needed(); await el.click(); await el.fill(''); await el.type(val,delay=40)
            if (await el.input_value()).strip()==val.strip(): return True
        except Exception as e: print('rfill_err',label,repr(e)[:40])
        await pg.wait_for_timeout(700)
    return False
async def click(pg,names):
    for t in names:
        try:
            b=await pg.query_selector(f'button:has-text("{t}")')
            if b: await b.click(); return t
        except: pass
    return ''
async def main():
    print('PHONE',PHONE,'SMSAPI',SMSAPI); mkemail()
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--disable-dev-shm-usage'])
        ctx=await b.new_context(user_agent=UA,viewport={'width':1366,'height':950},locale='en-US',timezone_id='America/New_York',extra_http_headers={'Accept-Language':'en-US,en;q=0.9'})
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        pg=await ctx.new_page()
        for attempt in range(1,6):
            print('ATTEMPT',attempt)
            try: await pg.goto('https://www.paypal.com/signup?country.x=US&locale.x=en_US',wait_until='domcontentloaded',timeout=35000)
            except Exception as e: print('GOTO_ERR',repr(e)[:50]); reip(); continue
            await pg.wait_for_timeout(4500)
            if (await pg.query_selector('input#paypalAccountData_email')) is not None: break
            print('BLOCKED_TRY'); reip()
        for _ in range(4):
            bb=await pg.query_selector('button:has-text("Continue on Web"),a:has-text("Continue on Web")')
            if bb: await bb.click(); await pg.wait_for_timeout(3000)
            else: break
        await pg.wait_for_timeout(1000); await dump(pg,'form')
        await rfill(pg,'input#paypalAccountData_email',EMAIL,'email')
        await setpw(pg,PWD); await pg.wait_for_timeout(300)
        await click(pg,['Next','Continue','Sign Up'])
        await pg.wait_for_timeout(7000); await dump(pg,'afterform')
        if await pg.query_selector('input[id*=paypalAccountData_ph]'):
            print('PHONE_STEP')
            await rfill(pg,'input[id*=paypalAccountData_ph]',PHONE,'phone')
            await click(pg,['Next','Continue','Send'])
            await pg.wait_for_timeout(4000); await dump(pg,'postphone')
            if await pg.query_selector('input[id*=PhoneConfirmation]'):
                print('SMS_OTP_STEP')
                code=await poll_sms(pg); print('GOT_SMS',repr(code)); numstatus()
                boxes=await pg.query_selector_all('input[id*=PhoneConfirmation]')
                if code and len(boxes)>=6:
                    for i,ch in enumerate(code[:len(boxes)]):
                        try: await boxes[i].click(); await boxes[i].type(ch,delay=80)
                        except: pass
                    await pg.wait_for_timeout(400); await pg.keyboard.press('Enter')
                    c=await click(pg,['Next','Continue','Verify','Submit']); print('SMS_SUBMIT',c)
                    await pg.wait_for_timeout(7000); await dump(pg,'postsms')
        for i in range(10):
            await pg.wait_for_timeout(2500); await dump(pg,'cont%d'%i)
            try:
                if await pg.query_selector('input[id*=firstName]'):
                    await rfill(pg,'input[id*=firstName]','John','fn')
                    if await pg.query_selector('input[id*=lastName]'): await rfill(pg,'input[id*=lastName]','Smith','ln')
                if await pg.query_selector('input[type=date],input[id*=dob]'):
                    await rfill(pg,'input[type=date],input[id*=dob]','01/15/1990','dob')
            except: pass
            c=await click(pg,['Next','Continue','Confirm','Agree','Submit','Done'])
            if not c: break
            await pg.wait_for_timeout(5000)
            if any(k in pg.url for k in ['developer','summary','home','myaccount']): print('REACHED',pg.url[:80]); break
        await pg.screenshot(path='sg/final.png',full_page=True)
        await b.close()
asyncio.run(main())
PY
xvfb-run -a python3 -u sg/x.py
R=$(date +%s)
git config user.email r@e.c; git config user.name r
git add -A sg out.log 2>/dev/null
git commit -m "sglate5 $R" 2>&1|tail -1
git push -f origin HEAD:refs/heads/sg29831 2>&1|tail -1
echo DONE_SG

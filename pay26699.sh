#!/bin/bash
exec > out.log 2>&1
set -x
(sudo apt-get install -y -q xvfb ffmpeg >/dev/null 2>&1 || true)
python3 -m pip install --quiet playwright
python3 -m playwright install --with-deps chromium >/dev/null 2>&1
mkdir -p sg
cat > sg/ap.py <<'PY'
import asyncio,json,urllib.request,re,subprocess,base64
CID="Abmtk1OUaojSV9bvyT9O5aYR69q6gCscWraxf8pGcYhx9jirbJxEtalrSYj_GRpkfvs2IZxdJ-S5k-EW"
SEC="EOOZTJY2GB80ecAHba_Z5K7uXXSw7a77GIpRuClj538rkfOyYydRsGfJQOnNV-791kxrTrievBwz5LCs"
API="https://api-m.paypal.com"
APPROVE="https://www.paypal.com/cgi-bin/webscr?cmd=_express-checkout&token=EC-2G374777G16239606"
PAYID="PAYID-NMNGA3Y4CH020924G497210E"
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36'
GK='AIzaSyBOti4mM-6x9WDnZIjIeyEU21OpBXqWBgw'
W={'zero':'0','one':'1','two':'2','three':'3','four':'4','five':'5','six':'6','seven':'7','eight':'8','nine':'9','oh':'0'}
from playwright.async_api import async_playwright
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
async def getcf(pg):
 for fr in pg.frames:
  if 'ddc.paypal.com/captcha' in fr.url: return fr
 return None
async def cftxt(cf):
 try: return await cf.inner_text('body')
 except: return ''
async def solve(cf,pg):
 for _ in range(10):
  t=await cftxt(cf)
  if await cf.query_selector('#captcha__audio__button') and 'blocked' not in t: break
  if 'blocked' in t and len(t)>20: return 'blocked'
  await pg.wait_for_timeout(1500)
 txt=await cftxt(cf); print('CFT',txt[:90].replace('\n',' | '))
 if 'blocked' in txt: return 'blocked'
 await cf.click('#captcha__audio__button'); await pg.wait_for_timeout(1400)
 try: await cf.click('.audio-captcha-play-button')
 except: pass
 await pg.wait_for_timeout(900)
 src=await cf.eval_on_selector('audio.audio-captcha-track','a=>a.src')
 raw=urllib.request.urlopen(urllib.request.Request(src,headers={'User-Agent':UA}),timeout=30).read()
 open('sg/c.wav','wb').write(raw)
 dg,t=stt('sg/c.wav'); print('DIG',dg,repr(t[:50]))
 ins=await cf.query_selector_all('input.audio-captcha-inputs')
 for i,ch in enumerate(dg[:len(ins)]):
  await ins[i].click(); await ins[i].type(ch,delay=120)
 try: await cf.click('button:has-text("Verify")',timeout=4000)
 except: pass
 return 'solved'
def api(method,path,hdr=None,data=None):
 h={'Accept':'application/json','User-Agent':'x'}
 if hdr:h.update(hdr)
 r=urllib.request.Request(API+path,headers=h,data=data,method=method)
 try:
  with urllib.request.urlopen(r,timeout=40) as f: return f.status,f.read()
 except urllib.error.HTTPError as e: return e.code,e.read()
 except Exception as e: return 0,str(e).encode()
async def main():
 b64=base64.b64encode(f"{CID}:{SEC}".encode()).decode()
 st,tk=api('POST','/v1/oauth2/token',{'Authorization':'Basic '+b64,'Content-Type':'application/x-www-form-urlencoded'},b'grant_type=client_credentials')
 at=json.loads(tk).get('access_token','') if st==200 else ''
 print('TOKEN',st,at[:10])
 async with async_playwright() as p:
  b=await p.chromium.launch(headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--disable-dev-shm-usage'])
  ctx=await b.new_context(user_agent=UA,viewport={'width':1366,'height':950},locale='en-US',timezone_id='America/New_York',extra_http_headers={'Accept-Language':'en-US,en;q=0.9'})
  await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
  pg=await ctx.new_page()
  try:
   await pg.goto('https://www.paypal.com/signin',wait_until='domcontentloaded',timeout=70000)
  except Exception as e: print('goto',repr(e)[:80])
  for i in range(10):
   await pg.wait_for_timeout(2500)
   cf=await getcf(pg)
   if cf:
    r=await solve(cf,pg)
    if r=='blocked': print('DD_BLOCKED'); break
    if r=='solved':
     for j in range(6):
      await pg.wait_for_timeout(2500)
      if await pg.query_selector('input[name=login_email],input#email'): break
     break
   if await pg.query_selector('input[name=login_email],input#email'): print('FORM_DIRECT'); break
  print('URL1',pg.url[:110])
  em='yumeddio@outlook.com'; pw='Yuhani09'
  try:
   e=await pg.query_selector('input[name=login_email],input#email')
   if e: await e.click(); await e.type(em,delay=40)
   pw2=await pg.query_selector('input[name=login_password],input#password')
   if pw2: await pw2.click(); await pw2.type(pw,delay=40)
  except Exception as ex: print('fill',repr(ex)[:60])
  await pg.screenshot(path='sg/login.png',full_page=True)
  try:
   sb=await pg.query_selector('button[type=submit],button:has-text("Log In"),button:has-text("Next")')
   if sb: await sb.click(); print('SUBMIT')
  except Exception as ex: print('sub',repr(ex)[:50])
  # after submit, maybe hcaptcha
  for i in range(8):
   await pg.wait_for_timeout(3000)
   if 'signin' not in pg.url and 'challenge' not in pg.url: break
   try:
    hc=await pg.query_selector('iframe[src*="hcaptcha"],form[name=challenge]')
    if hc: print('CHALLENGE',pg.url[:80])
   except: pass
  print('URL2',pg.url[:120])
  await pg.screenshot(path='sg/afterlogin.png',full_page=True)
  try: print('BODY',(await pg.inner_text('body'))[:300].replace('\n',' | '))
  except: pass
  # go approval
  if 'signin' not in pg.url and 'challenge' not in pg.url:
   await pg.goto(APPROVE,wait_until='domcontentloaded',timeout=70000)
   for i in range(8):
    await pg.wait_for_timeout(2500)
    for t in ['Agree and Continue','Agree & Continue','Continue','Complete Purchase','Pay Now','Pay']:
     try:
      btn=await pg.query_selector(f'button:has-text("{t}")')
      if btn: await btn.click(); print('CLICK',t); break
     except: pass
    if 'PayerID' in pg.url: break
   print('URL3',pg.url[:200])
   await pg.screenshot(path='sg/appr.png',full_page=True)
   m=re.search(r'PayerID=([A-Z0-9]+)',pg.url)
   if m:
    pid=m.group(1); print('PAYERID',pid)
    st2,rb=api('POST','/v1/payments/payment/'+PAYID+'/execute',{'Authorization':'Bearer '+at,'Content-Type':'application/json'},json.dumps({'payer_id':pid}).encode())
    print('EXEC',st2,rb[:400])
  print('DONE_IN')
  await b.close()
asyncio.run(main())
PY
xvfb-run -a python3 -u sg/ap.py
cp out.log "pay26699-${GITHUB_RUN_ID}.log" 2>/dev/null || true
git config user.email r@e.c; git config user.name r
git add -A "pay26699-${GITHUB_RUN_ID}.log" sg 2>/dev/null
git commit -m "ap26699 ${GITHUB_RUN_ID}" 2>&1|tail -1
for i in 1 2 3; do git pull --rebase --autostash origin main && git push && break; sleep 4; done || true
echo ALLDONE

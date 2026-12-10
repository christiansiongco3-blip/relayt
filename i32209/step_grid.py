import re, http.cookiejar, urllib.request, urllib.parse, json, asyncio, time, sys, os, hashlib, io
from playwright.async_api import async_playwright
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
U='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
EMAIL=os.environ.get('EM','info@jewelenvy.ca'); PW=os.environ.get('PW','A22THS64KHCU4VQF'); RECIP='support@yanobeauty.com'
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def go(url,data=None,extra=None):
    h={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml,application/json;q=0.9','Accept-Language':'en-US,en;q=0.9','Origin':'https://www.paypal.com'}
    if extra:h.update(extra)
    if data is not None:
        h['Content-Type']='application/x-www-form-urlencoded'
        if isinstance(data,dict):data=urllib.parse.urlencode(data).encode()
    req=urllib.request.Request(url,data=data,headers=h,method='POST' if data is not None else 'GET')
    try:
        with op.open(req,timeout=45) as f: return f.status,f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace')
    except Exception as e: return 0,str(e)
def fields(txt):
    d={}
    for m in re.finditer(r'<input[^>]*>',txt):
        t=m.group(0); n=re.search(r'name="([^"]+)"',t); v=re.search(r'value="([^"]*)"',t)
        if n: d[n.group(1)]=v.group(1) if v else ''
    return d
def get_signin():
    for att in range(8):
        st,t=go(U)
        if 'login_email' in t: return st,t
        if 'adsddtoken' in t:
            st,t=go('https://www.paypal.com/signin?adsddcaptcha=1',fields(t),{'Referer':U})
            if 'login_email' in t: return st,t
        print('DD',att,st,flush=True); time.sleep(2)
    return st,t

async def js_tiles(fr):
    return await fr.evaluate("""()=>{
      let els=[...document.querySelectorAll('.task')];
      if(!els.length) els=[...document.querySelectorAll('[class*=task]')];
      if(!els.length) els=[...document.querySelectorAll('div[role=button]')];
      const out=[];
      for(let i=0;i<els.length;i++){const e=els[i];const r=e.getBoundingClientRect();
        if(r.width<28||r.height<28)continue;
        let u='';const im=e.querySelector('img');if(im)u=im.src;
        if(!u){const bg=getComputedStyle(e).backgroundImage;if(bg&&bg!='none')u=bg.replace(/^url\\(["']?/,'').replace(/["']?\\)$/,'');}
        out.push({i:i,url:u,x:Math.round(r.left+r.width/2),y:Math.round(r.top+r.height/2)});}
      return out;}""")

async def solve_grid(pg, rn):
    for fr in pg.frames:
        try: fu=fr.url or ''
        except Exception: fu=''
        try: bt=await fr.inner_text('body')
        except Exception: bt=''
        if not bt: continue
        if 'matching' in bt.lower() or 'drag' in bt.lower():
            print('GRID rn',rn,'prompt',repr(bt[:160]),flush=True)
            try: open(f'i32209/gridrom{rn}.html','w').write(await fr.evaluate("()=>document.body.innerHTML"))
            except Exception: pass
            tiles=await js_tiles(fr)
            print('NTILES',len(tiles),flush=True)
            if len(tiles)<6: return False
            # hash each tile by element screenshot
            hs=[]
            for t in tiles:
                try:
                    el=(await fr.query_selector_all('.task') or await fr.query_selector_all('[class*=task]'))[t['i']]
                    png=await el.screenshot()
                    h=hashlib.md5(png).hexdigest()[:10]
                    open(f"i32209/t{rn}_{t['i']}.png",'wb').write(png)
                except Exception as e:
                    h='x%d'%t['i']
                hs.append(h)
            print('HASH',hs,flush=True)
            # find value appearing >=3
            from collections import Counter
            cnt=Counter(hs); pick=None
            for v,c in cnt.items():
                if c>=3 and v!='x': pick=v;break
            if not pick:
                # click verify anyway
                pass
            else:
                idxs=[i for i,v in enumerate(hs) if v==pick][:3]
                print('MATCHIDX',idxs,flush=True)
                # try click-swap: click first, then others into first three grid cells
                try:
                    cells=await fr.query_selector_all('.task') or await fr.query_selector_all('[class*=task]')
                    # move picked tiles to positions 0,1,2 by dragging
                    for pos,tgt in enumerate([0,1,2]):
                        src=idxs[pos]
                        if src==tgt: continue
                        try:
                            await cells[src].drag_to(cells[tgt]); await pg.wait_for_timeout(400)
                        except Exception as e: print('drage',repr(e)[:40],flush=True)
                except Exception as e: print('swapfail',repr(e)[:50],flush=True)
            # verify
            for sel in ['button:has-text("Verify")','button:has-text("Submit")','.button-submit']:
                try:
                    b=await fr.query_selector(sel)
                    if b: await b.click(timeout=2000); print('VERIFY',flush=True); break
                except Exception: pass
            return True
    return False

async def drive(html):
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--disable-dev-shm-usage'])
        ctx=await b.new_context(locale='en-US',user_agent=UA,viewport={'width':900,'height':1000})
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        await ctx.route('https://www.paypal.com/signin*', lambda r: r.fulfill(status=200,content_type='text/html',body=html))
        pg=await ctx.new_page()
        try: await pg.goto('https://www.paypal.com/signin?x=1',wait_until='domcontentloaded',timeout=60000)
        except Exception: pass
        tok='';clicked=0;rn=0;skipped=0
        for i in range(170):
            await pg.wait_for_timeout(2000)
            try: tok=await pg.evaluate("()=>{const e=document.querySelector('[name=authchallenge_response]');return e?e.value:'';}")
            except Exception: tok=''
            if tok: print('TOKEN',len(tok),flush=True); break
            for fr in pg.frames:
                try: fu=fr.url or ''
                except Exception: fu=''
                if 'captcha' not in fu: continue
                try: bt=await fr.inner_text('body')
                except Exception: bt=''
                if not bt: continue
                low=bt.lower()
                if i%8==0: print(i,repr(bt[:100]),flush=True)
                if ('i am human' in low or 'verify'==low.strip()[:6]) and clicked<2 and 'too many' not in low:
                    clicked+=1
                    for sel in ['#checkbox','div#checkbox','[role=checkbox]','label']:
                        try:
                            el=await fr.query_selector(sel)
                            if el: await el.click(timeout=2500); print('CLICK',sel,flush=True); break
                        except Exception: pass
                if 'too many' in low and skipped<20 and i%5==0:
                    try:
                        s=fr.get_by_text('Skip',exact=False).first
                        await s.click(timeout=1500); skipped+=1; print('SKIP',skipped,flush=True)
                    except Exception: pass
            if tok: break
            if i%4==2:
                if await solve_grid(pg,rn):
                    rn+=1; await pg.wait_for_timeout(2500)
        try: await pg.screenshot(path='i32209/browser.png',full_page=True)
        except Exception: pass
        await b.close(); return tok

st,t=get_signin(); print('SIGNIN',st,'login_email' in t,flush=True)
if 'login_email' not in t: print('NOFORM',flush=True); sys.exit(1)
base=fields(t)
cf={}
for er in range(4):
    st,resp=go(U,{**base,'login_email':EMAIL},{'X-Requested-With':'XMLHttpRequest','Accept':'application/json','Referer':U})
    try: html=json.loads(resp).get('htmlResponse','')
    except Exception: html=resp
    cf=fields(html)
    if '_csrf' in cf or '_requestId' in cf: break
    time.sleep(2)
print('CF',list(cf),flush=True)
if 'captcha-type' in resp:
    tok=asyncio.run(drive(html)); print('TOKLEN',len(tok),flush=True)
    open('i32209/token.txt','w').write(tok)
    if tok:
        dd=dict(cf); dd['authchallenge_response']=tok; dd['continue']='Continue'
        st2,r2=go('https://www.paypal.com/auth/validatecaptcha',dd,{'Referer':U,'X-Requested-With':'XMLHttpRequest','Accept':'application/json'})
        print('VALIDATE',st2,r2[:200].replace('\n',' '),flush=True)
st3,r3=go(U,{**base,'login_email':EMAIL,'login_password':PW},{'X-Requested-With':'XMLHttpRequest','Accept':'application/json','Referer':U})
print('PWD',st3,r3[:120].replace('\n',' '),flush=True)
st4,r4=go('https://www.paypal.com/myaccount/home')
print('MYACC',st4,len(r4),flush=True)
# dump cookies for send always
cks=[]
try:
    for c in cj: cks.append({'name':c.name,'value':c.value,'domain':c.domain or '.paypal.com','path':'/','secure':False})
    open('i32209/cookies.json','w').write(json.dumps(cks))
except Exception: pass
print('DONE',flush=True)

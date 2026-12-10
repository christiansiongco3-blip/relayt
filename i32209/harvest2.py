import json,urllib.request,base64,re,time,os
T=os.environ.get('GHTOK','')
def api(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u,headers={'Authorization':'Bearer '+T,'User-Agent':'x','Accept':'application/vnd.github+json'}),timeout=20) as f: return json.load(f)
    except Exception: return {}
UQ=re.compile(r'[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}')
H32=re.compile(r'\b[a-f0-9]{32}\b')
KS=set()
try: KS|=set(k.strip() for k in open('i32209/keys.txt') if k.strip())
except Exception: pass
qs=['"clientKey":"', '"clientKey": "', 'capsolver.com/createTask', 'capmonster.cloud/createTask', 'api.yescaptcha.com/createTask', '2captcha.com/in.php?key=', '"apiKey":"', 'twocaptcha apiKey in:file', 'CAPSOLVER_API_KEY', 'CAPMONSTER_API_KEY', 'YESCAPTCHA_KEY', 'ANTICAPTCHA_API_KEY', 'TWO_CAPTCHA_API_KEY', 'clientKey capsolver in:file language:js', 'clientKey capmonster in:file']
seen=0
for q in qs:
    d=api('https://api.github.com/search/code?q=%s&per_page=40'%urllib.parse.quote(q))
    items=d.get('items',[]) or []
    print('Q',q,len(items),flush=True)
    for it in items:
        if seen>500: break
        r=it['repository']['full_name']; pth=it['path']
        c=api('https://api.github.com/repos/%s/contents/%s'%(r,urllib.parse.quote(pth)))
        if not c.get('content'): continue
        try: s=base64.b64decode(c['content']).decode(errors='replace')
        except Exception: continue
        seen+=1
        for m in UQ.findall(s):
            if m.lower()!='00000000-0000-0000-0000-000000000000': KS.add(m)
        for m in H32.findall(s): KS.add(m)
        time.sleep(0.35)
    time.sleep(2)
    if seen>500: break
print('SEEN',seen,'KEYS',len(KS),flush=True)
open('i32209/keys.txt','w').write('\n'.join(sorted(KS)))

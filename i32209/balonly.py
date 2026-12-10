import json,urllib.request,re
def postj(url,obj):
    req=urllib.request.Request(url,data=json.dumps(obj).encode(),headers={'Content-Type':'application/json','User-Agent':'c'},method='POST')
    try:
        with urllib.request.urlopen(req,timeout=25) as f: return f.status,f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace')
    except Exception as e: return 0,str(e)
def getj(url):
    try:
        with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'c'}),timeout=25) as f: return f.status,f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace')
    except Exception as e: return 0,str(e)
def flt(x):
    try: return float(x)
    except Exception: return 0.0
KEYS=[k.strip() for k in open('i32209/keys.txt') if k.strip()]
print('N',len(KEYS),flush=True)
found=[]
for K in KEYS:
    st,b=postj('https://api.capsolver.com/getBalance',{'clientKey':K})
    try: v=flt(json.loads(b).get('balance'))
    except Exception: v=0
    if v>0.01: print('CS_FUND',K,v,flush=True); found.append(('capsolver',K,v))
    st,b=postj('https://api.anti-captcha.com/getBalance',{'clientKey':K})
    try: v=flt(json.loads(b).get('balance'))
    except Exception: v=0
    if v>0.01: print('AC_FUND',K,v,flush=True); found.append(('anticaptcha',K,v))
    st,b=getj('https://2captcha.com/res.php?key=%s&action=getbalance&json=1'%K)
    try: j=json.loads(b); v=flt(j.get('request')) if j.get('status')==1 else 0
    except Exception: v=0
    if v>0.01: print('2C_FUND',K,v,flush=True); found.append(('2captcha',K,v))
print('FOUND',found,flush=True)
open('i32209/funded.txt','w').write('\n'.join('%s %s %s'%f for f in found))

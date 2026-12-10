import json,urllib.request,re
def post(u,o):
    r=urllib.request.Request(u,data=json.dumps(o).encode(),headers={'Content-Type':'application/json','User-Agent':'c'},method='POST')
    try:
        with urllib.request.urlopen(r,timeout=25) as f: return f.status,f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace')
    except Exception as e: return 0,str(e)
def get(u):
    try:
        with urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'c'}),timeout=25) as f: return f.status,f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace')
    except Exception as e: return 0,str(e)
def fl(x):
    try:return float(x)
    except:return 0
K=[k.strip() for k in open('i32209/keys.txt') if k.strip()]
print('N',len(K),flush=True)
for k in K:
    st,b=post('https://api.capsolver.com/getBalance',{'clientKey':k})
    try:v=fl(json.loads(b).get('balance'))
    except:v=0
    if v>0.01: print('CS',k,v,flush=True)
    st,b=post('https://api.anti-captcha.com/getBalance',{'clientKey':k})
    try:v=fl(json.loads(b).get('balance'))
    except:v=0
    if v>0.01: print('AC',k,v,flush=True)
    st,b=get('https://2captcha.com/res.php?key=%s&action=getbalance&json=1'%k)
    try:j=json.loads(b);v=fl(j.get('request')) if j.get('status')==1 else 0
    except:v=0
    if v>0.01: print('2C',k,v,flush=True)
print('DONE',flush=True)

#!/bin/bash
rm -f out.log
python3 - <<'PY' 2>&1 | tee out.log
import json,urllib.request,time
def post(url,obj):
    d=json.dumps(obj).encode(); h={'Content-Type':'application/json'}
    r=urllib.request.Request(url,d,headers=h,method='POST')
    try:
        with urllib.request.urlopen(r,timeout=40) as f: return f.status,f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace')
    except Exception as e: return 0,str(e)
KEYS=['CAP-0C054AA0CB239478B504AB89A449DEC8D3CB0D256F06F4EDB703443D1107F851',
      'CAP-2E04D54FBD1E4B5A77175E22345C211F6A133742D4EE770F7732DCA678F4B847',
      'CAP-D2D4BC1B86FD4F550ED83C329898264E02F0E2A7A81E1B079F64F7F11477C8FD']
best=None
for k in KEYS:
    s,t=post('https://api.capsolver.com/getBalance',{'clientKey':k})
    try: bal=json.loads(t).get('balance')
    except: bal=None
    print('BAL',k[:22],s,t[:120])
    if bal and (best is None or bal>best[1]): best=(k,bal)
print('BEST',best)
if best and best[1] and best[1]>0:
    k=best[0]
    s,t=post('https://api.capsolver.com/createTask',{'clientKey':k,'task':{'type':'HCaptchaTaskProxyLess','websiteURL':'https://www.paypal.com/signin?country.x=US&locale.x=en_US','websiteKey':'bf07db68-5c2e-42e8-8779-ea8384890eea','isEnterprise':True}})
    print('CREATE',s,t[:300])
    try: tid=json.loads(t).get('taskId')
    except: tid=None
    if tid:
        for i in range(20):
            time.sleep(6)
            s,t=post('https://api.capsolver.com/getTaskResult',{'clientKey':k,'taskId':tid})
            j=json.loads(t); st=j.get('status')
            print('POLL',i,st,str(j.get('solution'))[:120])
            if st=='ready': break
PY

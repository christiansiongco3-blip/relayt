import json,urllib.request,time,urllib.parse
SITE='bf07db68-5c2e-42e8-8779-ea8384890eea'; PAGE='https://www.paypal.com/signin'
BASE='https://captcha.haqimi.uk'; CK='sk-flow-mint-2f9a7c1e4b8d6350'
def post(u,o):
    r=urllib.request.Request(u,data=json.dumps(o).encode(),headers={'Content-Type':'application/json','User-Agent':'c'},method='POST')
    try:
        with urllib.request.urlopen(r,timeout=30) as f: return f.status,f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace')
    except Exception as e: return 0,str(e)
print('reach',post(BASE+'/createTask',{}),flush=True)
st,b=post(BASE+'/createTask',{'clientKey':CK,'task':{'type':'HCaptchaTaskProxyLess','websiteURL':PAGE,'websiteKey':SITE}})
print('CREATE',st,b[:200],flush=True)
try: tid=json.loads(b).get('taskId')
except Exception: tid=None
if tid:
  for i in range(50):
    time.sleep(5)
    st,b=post(BASE+'/getTaskResult',{'clientKey':CK,'taskId':tid})
    print('R',i,st,b[:180],flush=True)
    try: j=json.loads(b)
    except Exception: j={}
    if j.get('status')=='ready':
      print('TOKEN',j.get('solution'),flush=True); break
    if j.get('status')=='failed': break

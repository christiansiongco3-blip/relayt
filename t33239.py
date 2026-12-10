import json,urllib.request,urllib.error,time
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
U='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
SITE='bf07db68-5c2e-42e8-8779-ea8384890eea'
def g(url,data):
    r=urllib.request.Request(url,data=json.dumps(data).encode(),headers={'Content-Type':'application/json','User-Agent':UA})
    try:
        with urllib.request.urlopen(r,timeout=25) as f: return f.read().decode()
    except urllib.error.HTTPError as e: return e.read().decode()
    except Exception as e: return 'ERR '+str(e)[:60]
keys=['CAP-2E04D54FBD1E4B5A77175E22345C211F6A133742D4EE770F7732DCA678F4B847','CAP-0C054AA0CB239478B504AB89A449DEC8D3CB0D256F06F4EDB703443D1107F851','CAP-D2D4BC1B86FD4F550ED83C329898264E02F0E2A7A81E1B079F64F7F11477C8FD']
K=keys[0]
types=['HCaptchaTaskProxyLess','HCaptchaTaskProxyless','HCaptchaTask','HCaptchaEnterpriseTaskProxyLess','HCaptchaEnterpriseTask','ReCaptchaV2TaskProxyLess']
for t in types:
    if t.startswith('ReCaptcha'):
        task={'type':t,'websiteURL':U,'websiteKey':'6Le-wvkSAAAAAPBMRTvw0Q4Muexq9bi0DJwx_mJ-'}
    else:
        task={'type':t,'websiteURL':U,'websiteKey':SITE,'userAgent':UA}
    print('TYPE',t,'->',g('https://api.capsolver.com/createTask',{'clientKey':K,'task':task})[:150],flush=True)
    time.sleep(1)
print('--- solve attempt with best types on paypal ---')
for t in ['HCaptchaTaskProxyLess','HCaptchaTask']:
    for KK in keys[:2]:
        r=g('https://api.capsolver.com/createTask',{'clientKey':KK,'task':{'type':t,'websiteURL':U,'websiteKey':SITE,'userAgent':UA}})
        print('CREATE',KK[:12],t,r[:120],flush=True)
        try: tid=json.loads(r).get('taskId')
        except Exception: tid=None
        if tid:
            for i in range(20):
                time.sleep(4)
                rr=g('https://api.capsolver.com/getTaskResult',{'clientKey':KK,'taskId':tid})
                print(' POLL',i,rr[:140],flush=True)
                try: j=json.loads(rr)
                except Exception: j={}
                if j.get('status')=='ready':
                    print('SOLVED',j.get('solution',{}).get('gRecaptchaResponse','')[:40]); raise SystemExit
                if j.get('errorId'): break
print('DONE')
# trig 1796908166

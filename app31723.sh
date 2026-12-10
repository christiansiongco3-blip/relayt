#!/bin/bash
exec > out.log 2>&1
set -x
python3 - <<'PY'
import re,http.cookiejar,urllib.request,urllib.parse,json
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
def mk():
    cj=http.cookiejar.CookieJar(); return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def go(op,url,data=None,extra=None):
    h={'User-Agent':UA,'Accept':'text/html,application/json;q=0.9','Accept-Language':'en-US,en;q=0.9','Origin':'https://www.paypal.com'}
    if extra:h.update(extra)
    if data is not None:
        h['Content-Type']='application/x-www-form-urlencoded'
        if isinstance(data,dict):data=urllib.parse.urlencode(data).encode()
    req=urllib.request.Request(url,data=data,headers=h,method='POST' if data is not None else 'GET')
    try:
        with op.open(req,timeout=45) as f:return f.status,f.read().decode(errors='replace')
    except urllib.error.HTTPError as e:return e.code,e.read().decode(errors='replace')
    except Exception as e:return 0,str(e)
def fields(t):
    d={}
    for m in re.finditer(r'<input[^>]*>',t):
        x=m.group(0);n=re.search(r'name="([^"]+)"',x);v=re.search(r'value="([^"]*)"',x)
        if n:d[n.group(1)]=v.group(1) if v else ''
    return d
U='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
email="info@jewelenvy.ca"
op=mk(); t=""
for attempt in range(5):
    st,t=go(op,U)
    print("GET",attempt,st,len(t),'login_email' in t)
    if 'login_email' in t: break
    f=fields(t)
    if not f: continue
    st,t=go(op,'https://www.paypal.com/signin?adsddcaptcha=1',f)
    print(" DD",st,len(t),'login_email' in t)
    if 'login_email' in t: break
if 'login_email' in t:
    f=fields(t); f['login_email']=email
    st2,t2=go(op,U,f,{'X-Requested-With':'XMLHttpRequest','Accept':'application/json','Referer':U})
    print("STEP1",st2,len(t2))
    try:
        j=json.loads(t2); html=j.get('htmlResponse','')
    except: html=t2
    print("FIELDS",list(fields(html)))
    txt=re.sub(r'<[^>]+>',' ',html); txt=re.sub(r'\s+',' ',txt)
    print("TEXT",txt[:1200])
else:
    print("DD_ALLFAIL")
print("DONE")
PY

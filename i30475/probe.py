import re, http.cookiejar, urllib.request, urllib.parse, json, sys
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
cj=http.cookiejar.CookieJar()
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def go(url,data=None,extra=None):
    h={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml,application/json;q=0.9','Accept-Language':'en-US,en;q=0.9','Origin':'https://www.paypal.com'}
    if extra: h.update(extra)
    if data is not None:
        h['Content-Type']='application/x-www-form-urlencoded'
        if isinstance(data,dict): data=urllib.parse.urlencode(data).encode()
    req=urllib.request.Request(url,data=data,headers=h,method='POST' if data is not None else 'GET')
    try:
        with op.open(req,timeout=45) as f: return f.status,f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace')
    except Exception as e: return 0,str(e)
def fields(txt):
    d={}
    for m in re.finditer(r'<input[^>]*>',txt):
        t=m.group(0)
        n=re.search(r'name="([^"]+)"',t); v=re.search(r'value="([^"]*)"',t)
        if n: d[n.group(1)]=v.group(1) if v else ''
    return d
U='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
st,t=go(U); print('GET1',st,len(t))
if 'login_email' not in t:
    f=fields(t); print('F1',list(f))
    st,t=go('https://www.paypal.com/signin?adsddcaptcha=1',f)
    print('POSTdd',st,len(t),'login_email' in t)
open('i30475/signin.html','w').write(t)
f=fields(t); print('FORMFIELDS',list(f))
m=re.findall(r'<form[^>]*action="([^"]*)"[^>]*>',t); print('FORMS',m)
for k in ('data-csrf','data-sessionid','data-csrf-token'):
    mm=re.search(k+r'="([^"]*)"',t)
    print(k, mm.group(1)[:30] if mm else None)
eps=sorted(set(re.findall(r'"(/signin[^"\\ ]{0,80})"',t)))[:20]
print('EPS',eps)
data=dict(f)
data['login_email']='yumeddio@outlook.com'
st2,t2=go(U,data,{'X-Requested-With':'XMLHttpRequest','Accept':'application/json, text/plain, */*','Referer':U})
print('EMAILSTEP',st2,len(t2),t2[:400].replace('\n',' '))
open('i30475/emailstep.txt','w').write(str(st2)+'\n'+t2)

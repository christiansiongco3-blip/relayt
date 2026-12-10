import re,http.cookiejar,urllib.request,urllib.parse
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
cj=http.cookiejar.CookieJar()
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
h={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml','Accept-Language':'en-US,en;q=0.9'}
def get(url,data=None,extra=None):
    hh=dict(h)
    if extra: hh.update(extra)
    req=urllib.request.Request(url,data=data,headers=hh,method='POST' if data else 'GET')
    try:
        with op.open(req,timeout=40) as f: return f.status,f.read().decode('utf-8','replace'),f.url
    except urllib.error.HTTPError as e: return e.code,e.read().decode('utf-8','replace'),url
    except Exception as e: return 0,repr(e),url
st,b,u=get('https://www.paypal.com/signin?country.x=US&locale.x=en_US')
print('GET',st,len(b),'login_email' in b)
f1={}
for m in re.finditer(r'<input[^>]*name="([^"]+)"[^>]*value="([^"]*)"',b): f1[m.group(1)]=m.group(2)
for m in re.finditer(r'<input[^>]*value="([^"]*)"[^>]*name="([^"]+)"',b): f1.setdefault(m.group(2),m.group(1))
print('ADS_FIELDS',list(f1))
st,b,u=get('https://www.paypal.com/signin?adsddcaptcha=1',urllib.parse.urlencode(f1).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':'https://www.paypal.com/signin'})
print('DDPOST',st,len(b),'login_email' in b)
# dump forms
for m in re.finditer(r'<form[^>]*>',b): print('FORM',m.group(0)[:300])
print('INPUTS', re.findall(r'<input[^>]*>',b)[:20])
print('HAS_CAPTCHA','hcaptcha' in b.lower(),'hsw' in b.lower(),'adsdd' in b.lower())
open('loginform.html','w').write(b)
print('DONE')

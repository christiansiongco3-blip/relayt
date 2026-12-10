import re,http.cookiejar,urllib.request,urllib.parse,time
UAS={'ipad':'Mozilla/5.0 (iPad; CPU OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1',
 'win':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36',
 'mac':'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36'}
SIGN='https://www.paypal.com/signin?country.x=US&locale.x=en_US'
def run(name,ua):
    cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    H={'User-Agent':ua,'Accept':'text/html,application/xhtml+xml','Accept-Language':'en-US,en;q=0.9','Accept-Encoding':'identity'}
    def req(url,data=None,extra=None):
        hh=dict(H)
        if extra: hh.update(extra)
        r=urllib.request.Request(url,data=data,headers=hh,method='POST' if data is not None else 'GET')
        try:
            with op.open(r,timeout=40) as f: return f.status,f.read().decode('utf-8','replace')
        except urllib.error.HTTPError as e: return e.code,e.read().decode('utf-8','replace')
        except Exception as e: return 0,repr(e)
    for i in range(7):
        st,b=req(SIGN); print(name,'GET',i,st,len(b),'login_email' in b,flush=True)
        if st==200 and 'login_email' in b: return b
        fs={}
        for m in re.finditer(r'<input[^>]*>',b):
            a=dict(re.findall(r'([\w\-:.]+)="([^"]*)"',m.group(0)))
            if a.get('name'): fs[a['name']]=a.get('value','')
        if i==0: print('DDHTML',b[:5000].replace('\n',' '),flush=True)
        if 'adsddtoken' in fs:
            for variant in [SIGN+'&adsddcaptcha=1', SIGN+'&adsddcaptcha=1&YWRzZGRjYXB0Y2hh=1']:
                st2,b2=req(variant,urllib.parse.urlencode(fs).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':SIGN,'X-Requested-With':'XMLHttpRequest'})
                print(name,'POST',i,st2,len(b2),'login_email' in b2,flush=True)
                if st2==200 and 'login_email' in b2: return b2
        time.sleep(3)
    return None
for n,ua in UAS.items():
    b=run(n,ua)
    print('RESULT',n,bool(b),flush=True)
    if b: break
print('DONE')

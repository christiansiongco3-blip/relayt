import re,http.cookiejar,urllib.request,urllib.parse,time
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
cj=http.cookiejar.CookieJar()
op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
H={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml','Accept-Language':'en-US,en;q=0.9'}
def req(url,data=None,extra=None):
    hh=dict(H)
    if extra: hh.update(extra)
    r=urllib.request.Request(url,data=data,headers=hh,method='POST' if data is not None else 'GET')
    try:
        with op.open(r,timeout=40) as f: return f.status,f.read().decode('utf-8','replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode('utf-8','replace')
    except Exception as e: return 0,repr(e)
for attempt in range(4):
    st,b=req('https://www.paypal.com/signin?country.x=US&locale.x=en_US')
    txt=re.sub(r'\s+',' ',re.sub(r'<(script|style)[^>]*>.*?</\1>','',b,flags=re.S))
    txt=re.sub(r'<[^>]+>',' ',txt)
    print('=== GET',attempt,st,len(b),'login_email' in b,flush=True)
    print('  names',re.findall(r'<input[^>]*name="([^"]+)"',b)[:15],flush=True)
    print('  text',txt[:250],flush=True)
    if st==200 and 'login_email' in b: print('GOTFORM',flush=True); break
    f={}
    for m in re.finditer(r'<input[^>]*name="([^"]+)"[^>]*value="([^"]*)"',b): f[m.group(1)]=m.group(2)
    if 'adsddtoken' in f:
        st2,b2=req('https://www.paypal.com/signin?adsddcaptcha=1&YWRzZGRjYXB0Y2hh=1',urllib.parse.urlencode(f).encode(),{'Content-Type':'application/x-www-form-urlencoded','Referer':'https://www.paypal.com/signin'})
        t2=re.sub(r'<[^>]+>',' ',re.sub(r'\s+',' ',re.sub(r'<(script|style)[^>]*>.*?</\1>','',b2,flags=re.S)))
        print('  POST',st2,len(b2),'login_email' in b2,'names',re.findall(r'<input[^>]*name="([^"]+)"',b2)[:15],flush=True)
        print('  text',t2[:250],flush=True)
        if st2==200 and 'login_email' in b2: print('GOTFORM after POST',flush=True); open('lf.html','w').write(b2); break
    time.sleep(8)
print('DONE')

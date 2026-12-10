import urllib.request,re
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'
def get(u):
    try:
        r=urllib.request.Request(u,headers={'User-Agent':UA,'Accept':'text/html'})
        with urllib.request.urlopen(r,timeout=30) as f: return f.status,f.read().decode('utf-8','replace'),f.url
    except urllib.error.HTTPError as e: return e.code,e.read().decode('utf-8','replace'),u
    except Exception as e: return 0,repr(e),u
for u in ['https://developer.paypal.com/','https://developer.paypal.com/developer/applications','https://developer.paypal.com/developer/applications/','https://developer.paypal.com/dashboard/','https://developer.paypal.com/home']:
    st,b,fu=get(u)
    txt=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',re.sub(r'<(script|style)[^>]*>.*?</\1>','',b,flags=re.S)))
    print('===',st,len(b),fu); print('  text:',txt[:220])
    print('  loginish:',[x for x in re.findall(r'href="([^"]+)"',b) if re.search(r'login|signin|auth',x,re.I)][:6])
    print('  pw:', 'password' in b.lower(), 'email:', 'email' in b.lower(), flush=True)
open('devroot.html','w').write(b)
print('DONE')

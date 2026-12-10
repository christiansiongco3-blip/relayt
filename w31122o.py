import urllib.request,re
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'
r=urllib.request.Request('https://developer.paypal.com/dashboard/',headers={'User-Agent':UA,'Accept':'text/html'})
b=urllib.request.urlopen(r,timeout=40).read().decode('utf-8','replace')
print('len',len(b))
open('dash.html','w').write(b)
for kw in [r'/api/[a-z0-9/_-]{2,60}',r'https://[a-z.]*paypal\.com/[A-Za-z0-9/_.-]{3,80}',r'signin[A-Za-z/?=&%_-]*',r'authorize[A-Za-z/?=&%_-]*']:
    ms=sorted(set(re.findall(kw,b)))
    print('==',kw,len(ms)); [print('  ',m) for m in ms[:40]]
# inline json config?
for m in re.finditer(r'window\.__[A-Z_]+__\s*=',b): print('GLOB',b[m.start():m.start()+200])
print('DONE')

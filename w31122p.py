import urllib.request,re
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36'
b=urllib.request.urlopen(urllib.request.Request('https://developer.paypal.com/dashboard/',headers={'User-Agent':UA}),timeout=40).read().decode('utf-8','replace')
for kw in ['authorize?redirect_uri','signin?returnUri','graphql','/sm/','apollo','sessionInfo','authToken','/dashboard/api']:
    for m in list(re.finditer(re.escape(kw),b))[:3]:
        print('##',kw,'@',m.start()); print(b[max(0,m.start()-160):m.start()+260].replace('\n',' ')); print()
# config blobs
for m in re.finditer(r'<script[^>]*src="([^"]+)"',b): print('SRC',m.group(1))
print('DONE')

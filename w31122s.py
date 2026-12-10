import urllib.request,re
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
r=urllib.request.Request('https://www.paypal.com/signin?country.x=US&locale.x=en_US',headers={'User-Agent':UA})
try:
    b=urllib.request.urlopen(r,timeout=40).read().decode('utf-8','replace')
except urllib.error.HTTPError as e: b=e.read().decode('utf-8','replace')
print('LEN',len(b))
print(b)

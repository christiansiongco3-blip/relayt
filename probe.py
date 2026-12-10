import urllib.request, urllib.parse, re
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
def http(url, hdr=None, timeout=25):
    h=dict(UA); h.update(hdr or {})
    try:
        r=urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout)
        return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except Exception as e:
        return 0, str(e).encode()
urls=[
 "https://search.gitee.com/api/v1/search?q=PAYPAL_CLIENT_SECRET&type=code&page=1",
 "https://search.gitee.com/api/v1/search?q=PAYPAL_CLIENT_SECRET&type=code&scope=code&page=1",
 "https://search.gitee.com/?q=PAYPAL_CLIENT_SECRET&type=code",
 "https://gitee.com/search?q=PAYPAL_CLIENT_SECRET&type=code",
 "https://so.gitee.com/?q=PAYPAL_CLIENT_SECRET",
 "https://gitee.com/api/v5/search/repositories?q=paypal%20payout&per_page=20",
 "https://www.bing.com/search?q=site%3Agitee.com+PAYPAL_CLIENT_SECRET&count=50",
]
for u in urls:
    st,b=http(u)
    t=b.decode('utf-8','replace')
    print("==",u,"->",st,len(b))
    print("   ",t[:400].replace("\n"," "))
    # extract gitee repo/path hits
    for m in set(re.findall(r'gitee\.com/([\w\-]+/[\w\-\.]+)/(?:blob|raw)/[^"\'<> ]+', t))[:0] if False else []:
        pass
    hits=sorted(set(re.findall(r'gitee\.com/([\w\-\.]+/[\w\-\.]+)/(?:blob|raw)/([\w\-/\.%]+)', t)))
    for h in hits[:10]: print("   HIT",h)

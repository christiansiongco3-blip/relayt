import urllib.request, re, json
UA={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}
def http(url, timeout=30):
    try:
        r=urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout)
        return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except Exception as e:
        return 0, str(e).encode()
st,b=http("https://search.gitee.com/assets/index-2ad95f7a.js")
print("js",st,len(b))
t=b.decode('utf-8','replace')
for m in re.finditer(r'so\.gitee\.com', t):
    print("CTX", t[max(0,m.start()-300):m.start()+300].replace("\n"," "))
    print("---")
for pat in [r'["\'](/v1/[a-zA-Z0-9_\-/]*)["\']', r'["\'](/[a-zA-Z0-9_\-/]*(?:search|query)[a-zA-Z0-9_\-/]*)["\']', r'baseURL[:=]["\'][^"\']+["\']']:
    print("PAT",pat)
    for m in sorted(set(re.findall(pat, t)))[:40]: print("   ",m)
# try endpoints
for u in ["https://so.gitee.com/v1/search?q=PAYPAL_CLIENT_SECRET&type=code",
          "https://so.gitee.com/v1/search/code?q=PAYPAL_CLIENT_SECRET",
          "https://so.gitee.com/v1/query?q=PAYPAL_CLIENT_SECRET&type=code",
          "https://so.gitee.com/v1/search?q=PAYPAL_CLIENT_SECRET",
          "https://so.gitee.com/v1?q=PAYPAL_CLIENT_SECRET&type=code"]:
    st,b=http(u); print("==",u,st,len(b)); print("   ",b[:500].decode('utf-8','replace').replace("\n"," "))

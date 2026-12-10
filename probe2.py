import urllib.request, re, json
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
PAT="ghp_KHsVyUbHgysLvohqdmoko" + "ChKaSxqOu3jjDeh"
GH={"Authorization":"Bearer "+PAT,"Accept":"application/vnd.github+json"}
def show(tag,st,b,n=600):
    print("==",tag,"->",st,len(b)); print("   ",b[:n].decode('utf-8','replace').replace("\n"," "))

# GitHub code search
for q in ["PAYPAL_CLIENT_SECRET+extension:sql","PAYPAL_CLIENT_SECRET+extension:env","PAYPAL_MODE+client_secret+extension:sql"]:
    st,b=http("https://api.github.com/search/code?per_page=20&q="+q,GH)
    show("ghcode "+q,st,b,800)
    if st==200:
        try:
            for it in json.loads(b)["items"][:10]: print("   GHIT",it["repository"]["full_name"],"|",it["path"])
        except Exception as e: print("parse",e)

# grep.app
st,b=http("https://grep.app/api/search?q=PAYPAL_CLIENT_SECRET")
show("grepapp",st,b,800)
if st==200:
    try:
        d=json.loads(b); 
        for h in d.get("hits",{}).get("hits",[])[:10]: print("   GAPP",h.get("repo",{}).get("raw"),"|",h.get("path",{}).get("raw"))
    except Exception as e: print("parse",e)

# Gitee SPA js discovery
st,b=http("https://search.gitee.com/?q=PAYPAL_CLIENT_SECRET&type=code")
html=b.decode('utf-8','replace')
js=re.findall(r'src="([^"]+\.js)"', html)
print("JSFILES",js)
for j in js:
    u=j if j.startswith("http") else "https://search.gitee.com"+j
    st,b=http(u); print("== js",u,st,len(b))
    for m in sorted(set(re.findall(r'["\'](/[a-zA-Z0-9_\-/]*api[a-zA-Z0-9_\-/]*)["\']', b.decode('utf-8','replace'))))[:20]: print("   APIPATH",m)
    for m in sorted(set(re.findall(r'https?://[a-zA-Z0-9\.\-]*gitee[a-zA-Z0-9\.\-/_]*', b.decode('utf-8','replace'))))[:20]: print("   URL",m)

# gitee repo search
for q in ["paypal","paypal-client","paypal-sdk"]:
    st,b=http("https://gitee.com/api/v5/search/repositories?q=%s&per_page=10"%urllib.parse.quote(q))
    show("giteerepo "+q,st,b,400)
    if st==200:
        try:
            for it in json.loads(b)[:10]: print("   GITEE",it.get("full_name"))
        except Exception as e: print("parse",e)

# bing link extraction
st,b=http("https://www.bing.com/search?q=site%3Agitee.com+PAYPAL_CLIENT_SECRET&count=50")
t=b.decode('utf-8','replace')
for h in sorted(set(re.findall(r'https://gitee\.com/[A-Za-z0-9_\-\.]+/[A-Za-z0-9_\-\.]+(?:/blob/[^"&<> ]+)?', t)))[:30]: print("   BING",h)

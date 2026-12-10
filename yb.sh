#!/bin/bash
pip install -q playwright 2>&1 | tail -2; python3 -m playwright install chromium 2>&1 | tail -3
exec > out.log 2>&1
python3 - <<"PY"
import json,re,urllib.parse
from playwright.sync_api import sync_playwright
B="https://yanobeauty.myshopify.com"
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
assets=set(); arts={}
with sync_playwright() as p:
    br=p.chromium.launch(headless=True,args=["--no-sandbox"])
    ctx=br.new_context(user_agent=UA,viewport={"width":1366,"height":900},locale="en-US")
    pg=ctx.new_page()
    def onresp(r):
        u=r.url
        if ".js" in u or ".json" in u: assets.add(u)
    pg.on("response",onresp)
    for path in ["/","/robots.txt","/sitemap.xml"]:
        try:
            resp=pg.goto(B+path,wait_until="networkidle",timeout=45000)
            print("URL",path,"status",resp.status if resp else None,"title",pg.title()[:60])
            arts[path]=pg.content()
            if path=="/": 
                # grab inline html scripts too
                html=pg.content()
                for m in re.findall(r'src="([^"]+\.js[^"]*)"',html): assets.add(urllib.parse.urljoin(B,m))
                for m in re.findall(r'href="([^"]+\.css[^"]*)"',html): assets.add(urllib.parse.urljoin(B,m))
        except Exception as e:
            print("ERR",path,e)
    # cart.js + meta via request
    for path in ["/cart.js","/meta.json","/products.json"]:
        try:
            r=ctx.request.get(B+path,timeout=30000)
            arts[path]=r.text()
            print("REQ",path,r.status,len(arts[path]))
        except Exception as e: print("ERRQ",path,e)
    # fetch assets
    n=0
    for u in sorted(assets):
        n+=1
        if n>120: break
        try:
            r=ctx.request.get(u,timeout=30000)
            arts[u]=r.text()
            print("A",r.status,len(arts[u]),u[:120])
        except Exception as e: print("AE",u[:80],e)
    br.close()
blob="\n".join(f"### {k}\n{v}" for k,v in arts.items())
open("all.txt","w").write(blob)
for k in ["/","/robots.txt"]:
    if k in arts: open("s_"+k.strip("/").replace("/","_") or "root",'w').write(arts[k])
pat=re.compile(r"(paypal[a-z._/]{0,40}|client_id[\"':= ]{0,4}[A-Za-z0-9_\-]{10,}|client_secret[\"':= ]{0,4}[A-Za-z0-9_\-]{10,}|pk_live_[A-Za-z0-9]+|pk_test_[A-Za-z0-9]+|sk_live_[A-Za-z0-9]+|merchant[_-]?id[\"':= ]{0,4}[A-Za-z0-9_.\-]{4,}|paypalobjects\.com[^\"' <]*|permanent_domain[\"':= ]{0,4}[^\"' ]+|paymentSettings[^}]{0,300})",re.I)
seen=set()
for k,v in arts.items():
    for m in pat.findall(v):
        s=m if isinstance(m,str) else m[0]
        if s.lower() not in seen:
            seen.add(s.lower()); print("HIT",k[:60],"::",s[:200])
PY

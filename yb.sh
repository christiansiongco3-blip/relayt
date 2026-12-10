#!/bin/bash
pip install -q playwright 2>&1|tail -1; python3 -m playwright install chromium 2>&1|tail -1
exec > out.log 2>&1
python3 - <<"PY"
import re,urllib.parse
from playwright.sync_api import sync_playwright
B="https://yanobeauty.myshopify.com"
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
arts={}; assets=set()
with sync_playwright() as p:
    br=p.chromium.launch(headless=True,args=["--no-sandbox"])
    ctx=br.new_context(user_agent=UA,viewport={"width":1366,"height":900},locale="en-US")
    pg=ctx.new_page()
    pg.on("response",lambda r: assets.add(r.url))
    try:
        pg.goto(B+"/",wait_until="domcontentloaded",timeout=40000); pg.wait_for_timeout(9000)
    except Exception as e: print("ERR goto",e)
    print("TITLE",pg.title()[:80]); print("FINAL",pg.url)
    html=pg.content(); open("root.html","w").write(html)
    for m in re.findall(r'src="([^"]+)"',html)+re.findall(r'href="([^"]+\.css[^"]*)"',html):
        assets.add(urllib.parse.urljoin(B,m))
    for path in ["/robots.txt","/sitemap.xml","/sitemap_products_1.xml","/cart.js","/meta.json"]:
        try:
            r=ctx.request.get(B+path,timeout=30000); arts[path]=r.text(); print("REQ",path,r.status,len(arts[path]))
        except Exception as e: print("ERRQ",path,e)
    # only theme/cdn assets, not checkout-web chunks (skip)
    th=[a for a in assets if ("/assets/" in a and "checkout-web" not in a) or "paypal" in a.lower() or a.endswith("cart.js")]
    print("THEME_ASSETS",len(th))
    for u in sorted(th)[:120]:
        try:
            r=ctx.request.get(u,timeout=30000); arts[u]=r.text(); print("A",r.status,len(arts[u]),u[:130])
        except Exception as e: print("AE",u[:80],e)
    br.close()
blob="\n".join(f"### {k}\n{v}" for k,v in arts.items())+"\n"+html
open("all.txt","w").write(blob)
pat=re.compile(r"(client_id[^,;\"']{0,60}|client_secret[^,;\"']{0,60}|paypal\.com/sdk[^\"' <]*|business[^,;\"']{0,60}|merchant[_-]?id[^,;\"']{0,40}|pk_live_[A-Za-z0-9]+|sk_live_[A-Za-z0-9]+|permanent_domain[^,;\"']{0,60}|paymentSettings[^}]{0,400}|\"country\":\"[^\"]*\"|\"currency\":\"[^\"]*\"|\"shopId\":[0-9]+)",re.I)
seen=set()
for k,v in list(arts.items())+[("root.html",html)]:
    for m in pat.findall(v):
        if m.lower() not in seen: seen.add(m.lower()); print("HIT",k[:50],"::",m[:220])
PY

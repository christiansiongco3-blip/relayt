#!/bin/bash
pip install -q playwright 2>&1|tail -1; python3 -m playwright install chromium 2>&1|tail -1
exec > out.log 2>&1
python3 - <<"PY"
import re,urllib.parse
from playwright.sync_api import sync_playwright
B="https://yanobeauty.com"
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
arts={}
with sync_playwright() as p:
    br=p.chromium.launch(headless=True,args=["--no-sandbox"])
    ctx=br.new_context(user_agent=UA,viewport={"width":1366,"height":900})
    pg=ctx.new_page()
    for path in ["/robots.txt","/sitemap.xml","/password"]:
        try:
            r=pg.goto(B+path,wait_until="domcontentloaded",timeout=40000); pg.wait_for_timeout(4000)
            arts[path]=pg.content(); print("G",path,r.status,len(arts[path]))
        except Exception as e: print("ERR",path,e)
    # theme assets from password page html
    html=arts.get("/password","")
    js=set(re.findall(r'src="([^"]+\.js[^"]*)"',html))
    for a in sorted(js):
        u=urllib.parse.urljoin(B,a)
        try:
            r=ctx.request.get(u,timeout=30000); arts[u]=r.text(); print("A",r.status,len(arts[u]),u[:120])
            rm=ctx.request.get(u+".map",timeout=20000); print("MAP",rm.status,u[:80])
            if rm.status==200: arts[u+".map"]=rm.text()[:200000]
        except Exception as e: print("AE",u[:80],e)
    br.close()
open("all.txt","w").write("\n".join(f"### {k}\n{v}" for k,v in arts.items()))
pat=re.compile(r"(client_id[^,;\"']{0,50}|client_secret[^,;\"']{0,60}|paypal[a-z._/-]{0,35}|sk_live_[A-Za-z0-9]+|pk_live_[A-Za-z0-9]+|merchant[_-]?id[^,;\"']{0,40}|shopify_pay|sourceMappingURL[^\"' ]*)",re.I)
seen=set()
for k,v in arts.items():
    for m in pat.findall(v):
        if m.lower() not in seen: seen.add(m.lower()); print("HIT",k[:60],"::",m[:200])
PY

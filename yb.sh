#!/bin/bash
pip install -q playwright 2>&1|tail -1; python3 -m playwright install chromium 2>&1|tail -1
exec > out.log 2>&1
python3 - <<"PY"
import re
from playwright.sync_api import sync_playwright
B="https://yanobeauty.com"
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
paths=["/.well-known/ucp","/.well-known/shopify/monorail/unstable/collect","/apps","/apps/paypal","/password.json","/localization","/browsing_context_suggestions.json","/recommendations/products.json?product_id=1&limit=4","/search/suggest.json?q=a&resources[type]=product"]
arts={}
with sync_playwright() as p:
    br=p.chromium.launch(headless=True,args=["--no-sandbox"])
    ctx=br.new_context(user_agent=UA,viewport={"width":800,"height":600})
    pg=ctx.new_page()
    pg.goto(B+"/",wait_until="domcontentloaded",timeout=40000); pg.wait_for_timeout(3000)
    for path in paths:
        try:
            r=ctx.request.get(B+path,timeout=25000); t=r.text(); arts[path]=t
            print("REQ",path,r.status,len(t),"|",t[:180].replace("\n"," "))
        except Exception as e: print("ERR",path,e)
    br.close()
open("all2.txt","w").write("\n".join(f"### {k}\n{v}" for k,v in arts.items()))
for k,v in arts.items():
    for m in re.finditer(r'(?i)(paypal[^,;"\']{0,60}|client_id[^,;"\']{0,40}|client_secret[^,;"\']{0,50}|merchant[_-]?id[^,;"\']{0,30}|AY[A-Za-z0-9_-]{18,})',v):
        print("HIT",k,"::",m.group(1)[:160])
PY

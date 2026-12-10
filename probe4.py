import urllib.request, re
UA={"User-Agent":"Mozilla/5.0 Chrome/120"}
def http(u,t=30):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t); return r.status,r.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
    except Exception as e: return 0,str(e).encode()
for u in ["https://so.gitee.com/assets/index-4a5ecc0a.js","https://search.gitee.com/assets/index-2ad95f7a.js"]:
    st,b=http(u); t=b.decode('utf-8','replace'); print("==",u,st,len(b))
    for kw in ["kV","widget","fetch(","/v1/","search?","indexea"]:
        for m in list(re.finditer(re.escape(kw),t))[:6]:
            print("  ["+kw+"]",t[max(0,m.start()-160):m.start()+200].replace("\n"," "))
    print("-----")

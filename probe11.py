import urllib.request, json, urllib.parse
UA={"User-Agent":"Mozilla/5.0 Chrome/120","Accept":"application/json"}
def http(u,t=20):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t); return r.status,r.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
    except Exception as e: return 0,str(e).encode()
st,b=http("https://api.indexea.com/v1/widget/wong1slagnlmzwvsu5ya")
print("WIDGET",st); print(b.decode('utf-8','replace')[:1600])
print("=== tree tests")
for u in ["https://gitee.com/api/v5/repos/waiting/TubeSavely-Backend/git/trees/master?recursive=1",
          "https://gitee.com/api/v5/repos/waiting/TubeSavely-Backend/contents/",
          "https://gitee.com/waiting/TubeSavely-Backend/raw/master/README.md",
          "https://gitee.com/waiting/TubeSavely-Backend/raw/master/.env"]:
    st,b=http(u); print("==",u,st,len(b)); print("   ",b[:300].decode('utf-8','replace').replace("\n"," "))
print("=== repo search")
for q in ["paypal","跨境","独立站","收款","shopify"]:
    u="https://gitee.com/api/v5/search/repositories?q=%s&sort=stars&order=desc&per_page=20"%urllib.parse.quote(q)
    st,b=http(u); print("==",q,st,len(b)); print("   ",b[:200].decode('utf-8','replace').replace("\n"," "))

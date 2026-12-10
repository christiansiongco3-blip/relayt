import urllib.request, re, json
UA={"User-Agent":"Mozilla/5.0 Chrome/120","Accept":"application/json"}
def http(u,t=20,data=None):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,data=data,headers=UA),timeout=t); return r.status,r.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
    except Exception as e: return 0,str(e).encode()
t=urllib.request.urlopen(urllib.request.Request("https://search.gitee.com/assets/index-2ad95f7a.js",headers=UA),timeout=30).read().decode('utf-8','replace')
i=t.find("searchWidgetSearchRaw=function")
print(t[i:i+2600])
W="wong1slagnlmzwvsu5ya"
for u in ["https://api.indexea.com/v1/search/widget/%s?q=PAYPAL_CLIENT_SECRET&from=0&size=10"%W,
          "https://api.indexea.com/v1/search/widget/%s?q=PAYPAL_CLIENT_SECRET&from=0&size=10&type=code"%W,
          "https://api.indexea.com/v1/search/widget/%s?q=PAYPAL_CLIENT_SECRET&from=0&size=10&query=&index="%W]:
    st,b=http(u); print("==",u,st,len(b)); print("   ",b[:900].decode('utf-8','replace').replace("\n"," "))

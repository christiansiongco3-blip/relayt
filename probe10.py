import urllib.request, json
UA={"User-Agent":"Mozilla/5.0 Chrome/120","Accept":"application/json"}
def http(u,t=20):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t); return r.status,r.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
    except Exception as e: return 0,str(e).encode()
W="wong1slagnlmzwvsu5ya"; Q="PAYPAL_CLIENT_SECRET"
for u in ["https://api.indexea.com/v1/widget/%s"%W,
          "https://api.indexea.com/v1/widget/%s/queries"%W,
          "https://api.indexea.com/v1/widget/%s/queries/code"%W,
          "https://api.indexea.com/v1/search/widget/%s?q=%s&from=0&size=3&index=1028"%(W,Q),
          "https://api.indexea.com/v1/search/widget/%s?q=%s&from=0&size=3&params=%s"%(W,Q,"%7B%22index%22%3A1028%7D"),
          "https://gitee.com/api/v5/repos/search?q=paypal&per_page=5",
          "https://gitee.com/api/v5/search/repositories?query=paypal&per_page=5",
          "https://gitee.com/api/v5/search/repositories?q=paypal&language=PHP&per_page=5"]:
    st,b=http(u); print("==",u,st,len(b)); print("   ",b[:600].decode('utf-8','replace').replace("\n"," "))

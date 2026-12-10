import urllib.request, re, json
UA={"User-Agent":"Mozilla/5.0 Chrome/120","Accept":"application/json"}
def http(u,t=20,data=None):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,data=data,headers=UA),timeout=t); return r.status,r.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
    except Exception as e: return 0,str(e).encode()
t=urllib.request.urlopen(urllib.request.Request("https://search.gitee.com/assets/index-2ad95f7a.js",headers=UA),timeout=30).read().decode('utf-8','replace')
for kw in ["searchWidgetSearchRaw","widgetDetailRaw","widgetDetail=","/search/widget/{widget}\"","path:\"/widgets"]:
    print("##",kw)
    ms=list(re.finditer(re.escape(kw),t))
    for m in ms[:2]:
        print("   ",t[max(0,m.start()-120):m.start()+420].replace("\n"," "))
W="wong1slagnlmzwvsu5ya"
for u in ["https://api.indexea.com/v1/widgets/%s"%W,
          "https://api.indexea.com/v1/search/widget/%s?q=PAYPAL&query=PAYPAL&from=0&size=10"%W,
          "https://api.indexea.com/v1/search/widget/%s?query=PAYPAL"%W]:
    st,b=http(u); print("==",u,st,len(b)); print("   ",b[:700].decode('utf-8','replace').replace("\n"," "))

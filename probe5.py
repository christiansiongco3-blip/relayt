import urllib.request, re, json
UA={"User-Agent":"Mozilla/5.0 Chrome/120"}
def http(u,t=25,hdr=None):
    h=dict(UA); h.update(hdr or {})
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=h),timeout=t); return r.status,r.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
    except Exception as e: return 0,str(e).encode()
st,b=http("https://search.gitee.com/assets/index-2ad95f7a.js"); t=b.decode('utf-8','replace')
for kw in ['localVarPath','/search','universal','SearchApi','searchContent','type=code','search_code','SearchRequest']:
    ms=list(re.finditer(re.escape(kw),t))
    print("##",kw,len(ms))
    for m in ms[:4]: print("   ",t[max(0,m.start()-200):m.start()+250].replace("\n"," "))
W="wong1slagnlmzwvsu5ya"
tries=[
 ("GET","https://api.indexea.com/v1/search?widget=%s&q=PAYPAL_CLIENT_SECRET"%W,None),
 ("GET","https://api.indexea.com/v1/search?widget=%s&query=PAYPAL_CLIENT_SECRET"%W,None),
 ("GET","https://api.indexea.com/v1/widgets/%s/search?q=PAYPAL_CLIENT_SECRET"%W,None),
 ("GET","https://api.indexea.com/v1/search/widget?widget=%s&q=PAYPAL_CLIENT_SECRET"%W,None),
 ("POST","https://api.indexea.com/v1/search",{"widget":W,"q":"PAYPAL_CLIENT_SECRET"}),
]
for m,u,d in tries:
    if m=="GET": st,b=http(u)
    else:
        st,b=http(u,25,{"Content-Type":"application/json"} if False else None) if False else (0,b"")
        try:
            req=urllib.request.Request(u,data=json.dumps(d).encode(),headers={**UA,"Content-Type":"application/json"})
            r=urllib.request.urlopen(req,timeout=25); st,b=r.status,r.read()
        except urllib.error.HTTPError as e: st,b=e.code,e.read()
        except Exception as e: st,b=0,str(e).encode()
    print("==",m,u,st,len(b)); print("   ",b[:400].decode('utf-8','replace').replace("\n"," "))

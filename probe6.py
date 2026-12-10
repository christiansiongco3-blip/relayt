import urllib.request, json, re
UA={"User-Agent":"Mozilla/5.0 Chrome/120","Accept":"application/json"}
def http(u,t=20,data=None,hdr=None):
    h=dict(UA); h.update(hdr or {})
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,data=data,headers=h),timeout=t); return r.status,r.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
    except Exception as e: return 0,str(e).encode()
W="wong1slagnlmzwvsu5ya"
Q="PAYPAL_CLIENT_SECRET"
tries=[
 "https://api.indexea.com/v1/widgets/%s"%W,
 "https://api.indexea.com/v1/search/widget/%s?q=%s&query=%s&from=0&size=20"%(W,Q,Q),
 "https://api.indexea.com/v1/search/widget/%s?q=%s&query=%s&page=1"%(W,Q,Q),
 "https://api.indexea.com/v1/queries/%s/search?q=%s&query=%s&from=0&size=20"%(W,Q,Q),
 "https://api.indexea.com/v1/search/widget/%s?query=%s"%(W,Q),
 "https://api.indexea.com/v1/searchs?widget=%s&q=%s"%(W,Q),
 "https://api.indexea.com/v1/search?app=%s&q=%s"%(W,Q),
]
for u in tries:
    st,b=http(u); print("==",u,st,len(b)); print("   ",b[:600].decode('utf-8','replace').replace("\n"," "))
for body in [{"query":Q,"q":Q,"from":0,"size":20},{"q":Q,"query":Q}]:
    u="https://api.indexea.com/v1/search/widget/%s"%W
    st,b=http(u,data=json.dumps(body).encode(),hdr={"Content-Type":"application/json"})
    print("==POST",u,st,len(b)); print("   ",b[:600].decode('utf-8','replace'))

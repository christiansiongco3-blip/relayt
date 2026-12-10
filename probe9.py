import urllib.request, re, json, urllib.parse
UA={"User-Agent":"Mozilla/5.0 Chrome/120","Accept":"application/json","Origin":"https://search.gitee.com","Referer":"https://search.gitee.com/"}
def http(u,t=20):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t); return r.status,r.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
    except Exception as e: return 0,str(e).encode()
W="wong1slagnlmzwvsu5ya"; Q="PAYPAL_CLIENT_SECRET"
base="https://api.indexea.com/v1/search/widget/%s?q=%s&from=0&size=5"%(W,Q)
for extra in ['&params={"type":"code"}', '&params=type:code', '&params=code', '&params={"type":"repository"}', '&type=code']:
    u=base+extra
    st,b=http(u); print("==",u,st,len(b)); print("   ",b[:300].decode('utf-8','replace').replace("\n"," "))
for qid in [1028,1029,1030,1031,1032,1033,988,1000]:
    u="https://api.indexea.com/v1/search/widget/%s?q=%s&from=0&size=3&query=%d"%(W,Q,qid)
    st,b=http(u); print("==QID",qid,st,len(b)); print("   ",b[:220].decode('utf-8','replace').replace("\n"," "))

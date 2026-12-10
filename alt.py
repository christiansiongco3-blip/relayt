import re,http.cookiejar,urllib.request,urllib.parse,json,time
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
EMAIL='a2empowerment@gmail.com'
CJ=http.cookiejar.CookieJar(); OP=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CJ))
def lg(*a,**k): print(' '.join(str(x) for x in a),flush=True)
def req(url,data=None,extra=None):
    h={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml,application/json;q=0.9','Origin':'https://www.paypal.com'}
    if extra: h.update(extra)
    if data is not None:
        h['Content-Type']='application/x-www-form-urlencoded'
        if isinstance(data,dict): data=urllib.parse.urlencode(data).encode()
    r=urllib.request.Request(url,data=data,headers=h,method='POST' if data is not None else 'GET')
    try:
        with OP.open(r,timeout=40) as f: return f.status,f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace')
    except Exception as e: return 0,str(e)
def fields(txt):
    d={}
    for m in re.finditer(r'<input[^>]*>',txt):
        t=m.group(0); n=re.search(r'name="([^"]+)"',t); v=re.search(r'value="([^"]*)"',t)
        if n: d[n.group(1)]=v.group(1) if v else ''
    return d
def flow(name,baseurl):
    CJ.clear()
    st,t=req(baseurl)
    if 'adsddtoken' in t:
        f=fields(t); st,t=req(baseurl+('&' if '?' in baseurl else '?')+'adsddcaptcha=1',f,{'Referer':baseurl})
    has_email='login_email' in t
    lg('ENTRY',name,'status',st,'form',has_email,'len',len(t))
    if not has_email: return
    b=fields(t)
    st,r=req(baseurl,{**b,'login_email':EMAIL},{'X-Requested-With':'XMLHttpRequest','Accept':'application/json','Referer':baseurl})
    cap='captcha-type' in r
    lg('EMAILSTEP',name,st,'CAPTCHA' if cap else 'NO-CAPTCHA',r[:90].replace('\n',' '))
for name,u in [('businessmanage','https://www.paypal.com/businessmanage/login'),
               ('signin_return','https://www.paypal.com/signin?country.x=US&locale.x=en_US&returnUri=%2Fmyaccount%2Fhome'),
               ('legacy_mpp','https://www.paypal.com/webapps/mpp/signin')]:
    try: flow(name,u)
    except Exception as e: lg('ERR',name,str(e)[:60])
print('DONE')

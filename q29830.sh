#!/bin/bash
rm -f out.log
python3 - <<'PY' 2>&1 | tee out.log
import http.cookiejar, urllib.request, urllib.parse, re
B='https://www.'+'paypal.com'
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
cj=http.cookiejar.CookieJar(); op=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cj))
def go(url,data=None,extra=None):
    h={'User-Agent':UA,'Accept':'text/html,application/xhtml+xml','Accept-Language':'en-US,en;q=0.9','Origin':B}
    if extra: h.update(extra)
    if data is not None:
        h['Content-Type']='application/x-www-form-urlencoded'
        if isinstance(data,dict): data=urllib.parse.urlencode(data).encode()
    req=urllib.request.Request(url,data=data,headers=h,method='POST' if data is not None else 'GET')
    try:
        with op.open(req,timeout=40) as f: return f.status,f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace')
    except Exception as e: return 0,str(e)
def fields(txt):
    d={}
    for m in re.finditer(r'<input[^>]*>',txt):
        t=m.group(0); n=re.search(r'name="([^"]+)"',t); v=re.search(r'value="([^"]*)"',t)
        if n: d[n.group(1)]=v.group(1) if v else ''
    return d
def frm(txt):
    m=re.search(r'<form[^>]*action="([^"]*)"',txt); return m.group(1) if m else None
for attempt in range(3):
    u=B+'/signin/forgotpassword?country.x=US&locale.x=en_US'
    st,t=go(u); a=frm(t)
    if a and 'adsdd' in t.lower():
        f=fields(t)
        s2,t2=go(B+a,f,{'Referer':u})
        print('DD try',attempt,s2,len(t2),'emailbox',('login_email' in t2),'cap',('captcha' in t2.lower()))
        if s2==200 and 'login_email' in t2:
            open('forgot_ok.html','w').write(t2)
            fb=fields(t2); print('FORM2',frm(t2),'FIELDS',list(fb))
            dp=dict(fb); dp['login_email']='sharpstudentdocuments@gmail.com'
            act=frm(t2) or '/signin/forgotpassword'
            s3,t3=go(B+act if act.startswith('/') else act, dp, {'X-Requested-With':'XMLHttpRequest','Referer':u})
            print('EMAILSTEP',s3,len(t3),'cap',('captcha' in t3.lower()),'sent',('sent' in t3.lower() or 'check your email' in t3.lower() or 'we sent' in t3.lower()))
            print('  head',t3[:300].replace('\n',' '))
            open('forgot_email_resp.txt','w').write(t3)
            break
    else:
        print('no form/adsdd',st,len(t))
PY

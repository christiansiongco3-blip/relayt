import urllib.request,urllib.error
UA='Mozilla/5.0'
bases=["https://sharp-student-docs.onrender.com","https://sharpstudentdoc.com","https://www.sharpstudentdoc.com"]
for b in bases:
    for path in ["/","/admin/login/","/accounts/login/"]:
        try:
            r=urllib.request.Request(b+path,headers={'User-Agent':UA})
            x=urllib.request.urlopen(r,timeout=30); s=x.status; body=x.read()[:300]
        except urllib.error.HTTPError as e:
            s=e.code; body=e.read()[:300] if e.fp else b''
        except Exception as e:
            print(b+path,'ERR',repr(e)[:80]); continue
        print(b+path,s,len(body),body[:90])
print('DONE')

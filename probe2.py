import urllib.request,urllib.error
UA='Mozilla/5.0'
names=["sharp-student-documents","sharpstudentdoc","sharpdocs","sharp-student-docs","sharpdocs-db","ssd-docs","sharp-student-doc"]
for n in names:
    b="https://%s.onrender.com/admin/login/"%n
    try:
        r=urllib.request.Request(b,headers={'User-Agent':UA}); x=urllib.request.urlopen(r,timeout=20); s=x.status; body=x.read()[:120]
    except urllib.error.HTTPError as e: s=e.code; body=e.read()[:120]
    except Exception as e: s='ERR'; body=repr(e)[:60].encode()
    print(n,s,len(body),body[:80])
print('DONE')

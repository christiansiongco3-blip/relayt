import urllib.request, ssl
ctx=ssl.create_default_context(); ctx.check_hostname=False; ctx.verify_mode=ssl.CERT_NONE
HOST='http://45.55.233.181'
paths=['/','/.env','/.git/config','/package.json','/back-end/routes/refreshData.js','/api/getDonation/query','/api/gettest/query','/users','/login','/favicon.ico','/README.md','/back-end/lib/db/dbconfig.js','/config.js','/.DS_Store','/robots.txt']
for p in paths:
    try:
        r=urllib.request.Request(HOST+p,headers={'User-Agent':'Mozilla/5.0','Host':'45.55.233.181'})
        with urllib.request.urlopen(r,timeout=15,context=ctx) as f:
            b=f.read(3000); print('OK',p,f.status,len(b)); print(b[:500].decode('utf-8','replace').replace('\n','\\n'))
    except urllib.error.HTTPError as e:
        b=e.read(500); print('HTTP',p,e.code,len(b), b[:120].decode('utf-8','replace'))
    except Exception as e:
        print('ERR',p,repr(e)[:120])

import os,json,base64,re,urllib.request,urllib.error
TOK=os.environ.get('GH','')
UA='Mozilla/5.0'
def api(path):
    r=urllib.request.Request('https://api.github.com'+path,headers={'Authorization':'Bearer '+TOK,'Accept':'application/vnd.github+json','User-Agent':UA})
    try: x=urllib.request.urlopen(r,timeout=30); return x.status,x.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
    except Exception as e: return 0,str(e).encode()
R='jgsmit/sharp_student_documents'
paths=['sharp_student_documents/.env','sharp_student_documents/sharp_student_documents/settings.py','sharp_student_documents/sharp_student_documents/paypal.py','sharp_student_documents/withdrawals/services.py','.env']
CID=re.compile(r'(A[A-Za-z0-9_\-]{40,90})')
SEC=re.compile(r'(?:SECRET|secret)\s*[=:]\s*["\']?([A-Za-z0-9_\-\.]{30,130})')
seen=set(); out=open('hist_secrets.txt','w')
for p in paths:
    s,b=api('/repos/%s/commits?path=%s&per_page=100'%(R,urllib.parse.quote(p)))
    try: cs=json.loads(b)
    except: print('commitfail',p,s); continue
    if not isinstance(cs,list): print('notlist',p,str(b)[:100]); continue
    print('commits',p,len(cs))
    for c in cs:
        sha=c['sha']
        s2,b2=api('/repos/%s/contents/%s?ref=%s'%(R,urllib.parse.quote(p),sha))
        if s2!=200: continue
        try: t=base64.b64decode(json.loads(b2).get('content','')).decode('utf-8','replace')
        except: continue
        for m in CID.finditer(t):
            v=m.group(1)
            if len(v)>40 and v not in seen:
                seen.add(v)
                # context
                i=m.start(); ctx=t[max(0,i-40):i+140].replace('\n',' ')
                out.write('%s\t%s\t%s\t%s\n'%(p,sha[:10],v,ctx))
                print('CID',p,sha[:10],v[:20])
out.close(); print('DONE')

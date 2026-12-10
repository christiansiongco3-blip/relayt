import imaplib, email, sys, urllib.request, ssl
from email.header import decode_header

def dh(v):
    if not v: return ''
    out=[]
    for p,e in decode_header(v):
        if isinstance(p,bytes):
            try: out.append(p.decode(e or 'utf-8','replace'))
            except Exception: out.append(p.decode('utf-8','replace'))
        else: out.append(p)
    return ''.join(out)

try:
    M=imaplib.IMAP4_SSL('imap.gmail.com',993,timeout=30)
    print('LOGIN',M.login('sharpstudentdocuments@gmail.com','ggbitqgcmhnzprew')[0],flush=True)
    typ,folders=M.list(); print('FOLDERS',[f.decode() for f in folders][:20],flush=True)
    for box in ['INBOX','"[Gmail]/All Mail"']:
        try: M.select(box)
        except Exception as ex: print('SELFAIL',box,repr(ex)[:60]); continue
        typ,data=M.search(None,'ALL')
        ids=data[0].split()
        print('BOX',box,'n=',len(ids),flush=True)
        for i in ids[-25:]:
            try:
                typ,d=M.fetch(i,'(BODY.PEEK[HEADER.FIELDS (SUBJECT FROM DATE TO)])')
                raw=d[0][1].decode('utf-8','replace')
                msg=email.message_from_string(raw)
                print('MSG',i.decode(),'|FROM',dh(msg.get('From')),'|SUBJ',dh(msg.get('Subject')),'|TO',dh(msg.get('To')),'|DATE',msg.get('Date'),flush=True)
            except Exception as ex: print('FETCHFAIL',repr(ex)[:50])
        try:
            typ,data=M.search(None,'(OR SUBJECT paypal FROM paypal.com)')
            print('PAYPAL_SEARCH',data[0][:400],flush=True)
        except Exception as ex: print('SRCHFAIL',repr(ex)[:60])
    M.logout()
except Exception as e:
    print('IMAPERR',type(e).__name__,repr(e)[:200],flush=True)

for url in ['https://www.paypal.com/signin?country.x=US&locale.x=en_US','https://developer.paypal.com/']:
    try:
        req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'})
        r=urllib.request.urlopen(req,timeout=30); b=r.read()
        print('PROBE',url,r.status,len(b),b'login_email' in b,flush=True)
    except Exception as e:
        print('PROBEERR',url,repr(e)[:100],flush=True)
print('DONE')

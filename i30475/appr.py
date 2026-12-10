import imaplib, email, re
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
def body(raw):
    msg=email.message_from_string(raw); txt=''
    if msg.is_multipart():
        for pt in msg.walk():
            if pt.get_content_type() in ('text/plain','text/html'):
                try: txt+=pt.get_payload(decode=True).decode('utf-8','replace')
                except Exception: pass
    else:
        try: txt=msg.get_payload(decode=True).decode('utf-8','replace')
        except Exception: pass
    return msg,txt
try:
    M=imaplib.IMAP4_SSL('imap.gmail.com',993,timeout=30)
    print('LOGIN',M.login('sharpstudentdocuments@gmail.com','ggbitqgcmhnzprew')[0],flush=True)
    M.select('"[Gmail]/All Mail"')
    for q in ['(OR FROM paypal.com SUBJECT paypal)','(FROM sharpstudentdoc.com)','(SUBJECT "SharpDocs")','(FROM docsity.com)','(SUBJECT "verif")']:
        typ,data=M.search(None,q); ids=data[0].split()
        print('=== QUERY',q,'n=',len(ids),flush=True)
        for i in ids[-12:]:
            try:
                typ,d=M.fetch(i,'(RFC822)')
                msg,txt=body(d[0][1].decode('utf-8','replace'))
                t2=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',txt))
                print('MSG',i.decode(),'|FROM',dh(msg.get('From')),'|SUBJ',dh(msg.get('Subject')),'|TO',dh(msg.get('To')),flush=True)
                for kw in ['paypal','client_id','client id','business','primary','email','account','verify','password','restrict']:
                    mm=re.search(kw,t2,re.I)
                    if mm: print('   ..',t2[max(0,mm.start()-50):mm.start()+110],flush=True)
            except Exception as ex: print('BF',repr(ex)[:50],flush=True)
    M.logout()
except Exception as e:
    print('IMAPERR',type(e).__name__,repr(e)[:200],flush=True)
print('DONE')

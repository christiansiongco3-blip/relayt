import imaplib, email, sys, re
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

def body_of(raw):
    msg=email.message_from_string(raw)
    txt=''
    if msg.is_multipart():
        for part in msg.walk():
            ct=part.get_content_type()
            if ct in ('text/plain','text/html'):
                try: txt+=part.get_payload(decode=True).decode('utf-8','replace')
                except Exception: pass
    else:
        try: txt=msg.get_payload(decode=True).decode('utf-8','replace')
        except Exception: pass
    return msg, txt

try:
    M=imaplib.IMAP4_SSL('imap.gmail.com',993,timeout=30)
    print('LOGIN',M.login('sharpstudentdocuments@gmail.com','ggbitqgcmhnzprew')[0],flush=True)
    M.select('"[Gmail]/All Mail"')
    typ,data=M.search(None,'(OR FROM paypal.com SUBJECT paypal)')
    ids=data[0].split()
    print('PAYPAL_MSGS n=',len(ids),flush=True)
    for i in ids[-40:]:
        try:
            typ,d=M.fetch(i,'(BODY.PEEK[HEADER.FIELDS (SUBJECT FROM DATE TO)])')
            raw=d[0][1].decode('utf-8','replace')
            m=email.message_from_string(raw)
            print('MSG',i.decode(),'|FROM',dh(m.get('From')),'|SUBJ',dh(m.get('Subject')),'|DATE',m.get('Date'),flush=True)
        except Exception as ex: print('FF',repr(ex)[:40],flush=True)
    for i in ids[-8:]:
        try:
            typ,d=M.fetch(i,'(RFC822)')
            msg,txt=body_of(d[0][1].decode('utf-8','replace'))
            txt2=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',txt))
            print('=== BODY',i.decode(),'SUBJ',dh(msg.get('Subject')),flush=True)
            for kw in ['password','reset','link','account','business','verify','restrict','confirm','login','primary','email address']:
                for mm in re.finditer(kw,txt2,re.I):
                    print('   ..',txt2[max(0,mm.start()-60):mm.start()+120],flush=True)
                    break
            urls=re.findall(r'https?://[^\s"\'<>]+',txt)
            for u in urls[:6]:
                if 'paypal' in u: print('   URL',u[:200],flush=True)
        except Exception as ex: print('BF',repr(ex)[:60],flush=True)
    M.logout()
except Exception as e:
    print('IMAPERR',type(e).__name__,repr(e)[:200],flush=True)
print('DONE')

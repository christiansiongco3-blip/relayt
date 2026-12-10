import imaplib, email
from email.header import decode_header
def dh(v):
    if not v: return ''
    out=[]
    for p,e in decode_header(v):
        if isinstance(p,bytes):
            out.append(p.decode(e or 'utf-8','replace'))
        else: out.append(p)
    return ''.join(out)
def text(msg):
    if msg.is_multipart():
        for p in msg.walk():
            if p.get_content_type()=='text/plain':
                try: return p.get_payload(decode=True).decode('utf-8','replace')
                except Exception: pass
        for p in msg.walk():
            if p.get_content_type()=='text/html':
                try: return p.get_payload(decode=True).decode('utf-8','replace')
                except Exception: pass
    else:
        try: return msg.get_payload(decode=True).decode('utf-8','replace')
        except Exception: return str(msg.get_payload())[:500]
    return ''
M=imaplib.IMAP4_SSL('imap.gmail.com',993,timeout=30)
M.login('sharpstudentdocuments@gmail.com','ggbitqgcmhnzprew')
for box,ids in [('INBOX',[b'404',b'407']),('"[Gmail]/All Mail"',[b'23',b'416',b'419'])]:
    M.select(box)
    for i in ids:
        try:
            typ,d=M.fetch(i,'(RFC822)')
            msg=email.message_from_bytes(d[0][1])
            print('=====',box,i.decode(),'FROM',dh(msg.get('From')),'TO',dh(msg.get('To')),'SUBJ',dh(msg.get('Subject')),'DATE',msg.get('Date'),flush=True)
            t=text(msg)
            print(t[:1500].replace('\r',''),flush=True)
        except Exception as ex: print('FETCHFAIL',i,repr(ex)[:80])
# broader searches
M.select('"[Gmail]/All Mail"')
for crit in ['(TO paypal.com)','(TO "jripperpadre")','(TO "examsguide3")','(SUBJECT "client id")','(SUBJECT "app")','(FROM "jripperpadre")']:
    try:
        typ,d=M.search(None,crit); print('SEARCH',crit,d[0][:300],flush=True)
    except Exception as ex: print('SEARCHFAIL',crit,repr(ex)[:60])
M.logout()
print('DONE')

#!/bin/bash
rm -f out.log
python3 - <<'PY' 2>&1 | tee out.log
import imaplib, email
U='sharpstudentdocuments@gmail.com'; P='ggbitqgcmhnzprew'
M=imaplib.IMAP4_SSL('imap.gmail.com',993,timeout=40); M.login(U,P)
M.select('"[Gmail]/All Mail"',readonly=True)
for i in [b'9',b'10',b'12',b'355',b'360']:
    typ,dd=M.fetch(i,'(RFC822)')
    for p in dd:
        if isinstance(p,tuple):
            msg=email.message_from_bytes(p[1])
            print('=====',i.decode(),'SUBJ',msg.get('Subject'),'FROM',msg.get('From'),'DATE',msg.get('Date'))
            body=''
            if msg.is_multipart():
                for part in msg.walk():
                    if part.get_content_type()=='text/plain':
                        body=part.get_payload(decode=True).decode(errors='replace'); break
            else:
                body=msg.get_payload(decode=True).decode(errors='replace') if msg.get_payload(decode=True) else str(msg.get_payload())
            print(body[:700])
PY

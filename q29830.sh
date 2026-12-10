#!/bin/bash
rm -f out.log
python3 - <<'PY' 2>&1 | tee out.log
import imaplib
U='sharpstudentdocuments@gmail.com'; P='ggbitqgcmhnzprew'
M=imaplib.IMAP4_SSL('imap.gmail.com',993,timeout=40); M.login(U,P)
M.select('"[Gmail]/All Mail"',readonly=True)
for i in [b'9',b'10',b'12',b'355',b'360']:
    typ,dd=M.fetch(i,'(RFC822)')
    for p in dd:
        if isinstance(p,tuple):
            raw=p[1].decode(errors='replace')
            print('=====',i.decode(),'=====')
            print(raw[:1200])
PY

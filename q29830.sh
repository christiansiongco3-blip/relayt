#!/bin/bash
rm -f out.log
python3 - <<'PY' 2>&1 | tee out.log
import imaplib
U='sharpstudentdocuments@gmail.com'; P='ggbitqgcmhnzprew'
M=imaplib.IMAP4_SSL('imap.gmail.com',993,timeout=40)
print('LOGIN', M.login(U,P))
M.select('"[Gmail]/All Mail"',readonly=True)
for i in [b'23',b'416',b'419']:
    typ,dd=M.fetch(i,'(RFC822)')
    print('========== UID',i.decode(),'==========')
    for part in dd:
        if isinstance(part,tuple):
            print(part[1].decode(errors='replace')[:4000])
PY

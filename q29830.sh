#!/bin/bash
rm -f out.log
python3 - <<'PY' 2>&1 | tee out.log
import imaplib
U='sharpstudentdocuments@gmail.com'; P='ggbitqgcmhnzprew'
M=imaplib.IMAP4_SSL('imap.gmail.com',993,timeout=40); M.login(U,P)
for box in ['INBOX','"[Gmail]/All Mail"','"[Gmail]/Sent Mail"']:
    try:
        M.select(box,readonly=True)
        for crit in ['(BODY "themanpappylove")','(BODY "V4DBGQNN")','(BODY "AUGpWN3w")','(BODY "password")']:
            typ,d=M.search(None,crit); ids=d[0].split()
            print('BOX',box,'CRIT',crit,'n',len(ids),ids[-6:])
    except Exception as e: print('F',box,repr(e))
# bodies of any message containing themanpappylove
M.select('"[Gmail]/All Mail"',readonly=True)
typ,d=M.search(None,'(BODY "themanpappylove")'); ids=d[0].split()
for i in ids[-6:]:
    typ,dd=M.fetch(i,'(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])')
    print('H',i.decode(), dd[0][1].decode(errors='replace').replace('\n',' ')[:180] if dd and dd[0] else '')
PY

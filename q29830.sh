#!/bin/bash
rm -f out.log
python3 - <<'PY' 2>&1 | tee out.log
import imaplib
U='sharpstudentdocuments@gmail.com'; P='ggbitqgcmhnzprew'
M=imaplib.IMAP4_SSL('imap.gmail.com',993,timeout=40); print('LOGIN',M.login(U,P))
M.select('"[Gmail]/All Mail"',readonly=True)
for crit in ['(BODY "paypal")','(BODY "payout")','(SUBJECT "verify")','(SUBJECT "account")','(FROM "service@paypal")','(FROM "paypal")']:
    typ,d=M.search(None,crit); ids=d[0].split(); print('CRIT',crit,'n',len(ids),ids[-12:])
    for i in ids[-12:]:
        typ,dd=M.fetch(i,'(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE TO)])')
        if dd and dd[0]:
            print('  H',i.decode(),dd[0][1].decode(errors='replace').replace('\n',' | ')[:220])
PY

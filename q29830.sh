#!/bin/bash
rm -f out.log
python3 - <<'PY' 2>&1 | tee out.log
import imaplib
U='sharpstudentdocuments@gmail.com'; P='ggbitqgcmhnzprew'
M=imaplib.IMAP4_SSL('imap.gmail.com',993,timeout=40); print('LOGIN',M.login(U,P))
for box in ['"[Gmail]/Sent Mail"']:
    M.select(box,readonly=True)
    typ,d=M.search(None,'ALL'); ids=d[0].split(); print('SENT n',len(ids))
    for i in ids[-8:]:
        typ,dd=M.fetch(i,'(BODY.PEEK[HEADER.FIELDS (FROM TO SUBJECT DATE)])')
        if dd and dd[0]: print(' H',dd[0][1].decode(errors='replace').replace('\n',' | ')[:200])
    for i in ids[-3:]:
        typ,dd=M.fetch(i,'(BODY.PEEK[TEXT])')
        for p in dd:
            if isinstance(p,tuple): print(' BODY',p[1].decode(errors='replace')[:500])
PY

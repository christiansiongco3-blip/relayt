#!/bin/bash
python3 - <<'PY' 2>&1
import imaplib, email, sys
U='sharpstudentdocuments@gmail.com'; P='ggbitqgcmhnzprew'
try:
    M=imaplib.IMAP4_SSL('imap.gmail.com',993,timeout=40)
    print('LOGIN', M.login(U,P))
except Exception as e:
    print('LOGINFAIL',repr(e)); sys.exit()
try:
    print('LIST', M.list())
except Exception as e: print('LISTFAIL',repr(e))
for box in ['INBOX','"[Gmail]/All Mail"','"[Gmail]/Spam"']:
    try:
        r=M.select(box,readonly=True); print('SEL',box,r)
        if r[0]!='OK': continue
        typ,data=M.search(None,'ALL')
        ids=data[0].split(); print('BOX',box,'count',len(ids))
        # search paypal
        typ,d2=M.search(None,'(OR FROM "paypal" SUBJECT "paypal")')
        pids=d2[0].split(); print('PAYPALHITS',box,len(pids), pids[-25:])
        for i in pids[-25:]:
            typ,dd=M.fetch(i,'(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])')
            if dd and dd[0]:
                h=dd[0][1].decode(errors='replace')
                print('--',i.decode(),h.replace('\n',' | ')[:300])
    except Exception as e: print('BOXFAIL',box,repr(e))
PY
# trig 1796904806

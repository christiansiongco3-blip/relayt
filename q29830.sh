#!/bin/bash
rm -f out.log
python3 - <<'PY' 2>&1 | tee out.log
import imaplib, email, sys
U='sharpstudentdocuments@gmail.com'; P='ggbitqgcmhnzprew'
try:
    M=imaplib.IMAP4_SSL('imap.gmail.com',993,timeout=40)
    print('LOGIN', M.login(U,P))
except Exception as e:
    print('LOGINFAIL',repr(e)); sys.exit()
try: print('LIST', M.list())
except Exception as e: print('LISTFAIL',repr(e))
for box in ['INBOX','"[Gmail]/All Mail"','"[Gmail]/Spam"','"[Gmail]/Trash"']:
    try:
        r=M.select(box,readonly=True); print('SEL',box,r)
        if r[0]!='OK': continue
        for crit in ['(OR FROM "paypal.com" SUBJECT "paypal")','(FROM "paypal")','(SUBJECT "reset")','(SUBJECT "paypal")']:
            typ,d2=M.search(None,crit)
            pids=d2[0].split(); print('HITS',box,crit,len(pids),pids[-15:])
        typ,d2=M.search(None,'ALL'); allids=d2[0].split()
        # print headers of last 40
        for i in allids[-40:]:
            typ,dd=M.fetch(i,'(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])')
            if dd and dd[0]:
                h=dd[0][1].decode(errors='replace').replace('\n',' | ')
                print('H',i.decode(),h[:250])
    except Exception as e: print('BOXFAIL',box,repr(e))
PY

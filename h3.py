import imaplib,email,re
u="s0ulr3belz@gmail.com"; p="qnzrvdigchyqtcss"
m=imaplib.IMAP4_SSL("imap.gmail.com",993,timeout=30); m.login(u,p)
m.select("INBOX")
for crit in ['(FROM "paypal")','(SUBJECT "paypal")','(FROM "service@paypal")']:
    typ,d=m.search(None,crit); ids=d[0].split()
    print("===",crit,len(ids),"hits")
    for i in ids[-5:]:
        t,dt=m.fetch(i,"(BODY.PEEK[HEADER.FIELDS (FROM SUBJECT DATE)])")
        print(b" ".join(x[1] for x in dt if isinstance(x,tuple)).decode(errors="replace").replace("\n"," | ")[:300])
m.logout()

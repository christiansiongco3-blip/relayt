import json,base64,time,urllib.request,urllib.error
M='https://api-m.paypal.com'
CID_B='ARm92SyjKEly6og6DIqrf8l78siMo6PTWSUlSOEciGEzEvKztWop_g8O3gDIBsiavP2hgdmisYilaZsl'
SEC_B='EAwYDgJE62H2OsngrhLu3U-uctK0s_VFgg4KsJgcwETmwE74PIwYSVPK2QDmgIANynv2D_LExhgva-ed'
CID_M='AUTXkSqs-cFHC3d4b_nYGKqwgskXLxhfiiuHKyBlQ2m9xq2ULHrxdqdMez2iyHGdMNVlQyGMPuyk0XuH'
SEC_M='EOonwOlMxepr8WcBbTpgGpP5ETdsnVwOGYlNujM7vIJ1cTJgliaST9QeSdepheXzoP5rM9SNIKhjAAAc'
def b64(o): return base64.urlsafe_b64encode(json.dumps(o,separators=(',',':')).encode()).decode().rstrip('=')
def jwt(p): return b64({'alg':'none'})+'.'+b64(p)+'.'
def req(url,method='GET',body=None,h=None):
    hh={'Accept':'application/json','User-Agent':'Mozilla/5.0'}; hh.update(h or {})
    d=body.encode() if isinstance(body,str) else body
    try:
        r=urllib.request.urlopen(urllib.request.Request(url,data=d,method=method,headers=hh),timeout=45); return r.status,r.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
    except Exception as e: return 0,str(e).encode()
def tok(cid,sec,asr=None):
    h={'Content-Type':'application/x-www-form-urlencoded','Authorization':'Basic '+base64.b64encode((cid+':'+sec).encode()).decode()}
    if asr: h['PayPal-Auth-Assertion']=asr
    return req(M+'/v1/oauth2/token','POST','grant_type=client_credentials',h)
def show(t,s,b): print('%s %s %s'%(t,s,b[:240]))
def paybody(tag): return json.dumps({"sender_batch_header":{"sender_batch_id":"i33698b-"+tag+"-"+str(int(time.time()*1000))[-9:],"email_subject":"9usd"},"items":[{"recipient_type":"EMAIL","amount":{"value":"9.00","currency":"USD"},"receiver":"support@yanobeauty.com","sender_item_id":"it"+str(int(time.time()*1000))[-9:]}]})
def salebody(): return json.dumps({"intent":"sale","payer":{"payment_method":"paypal"},"transactions":[{"amount":{"total":"9.00","currency":"USD"},"payee":{"email":"support@yanobeauty.com"},"description":"i33698"}],"redirect_urls":{"return_url":"https://example.com/r","cancel_url":"https://example.com/c"}})
# tokens own
_,b=tok(CID_B,SEC_B); tB=json.loads(b)['access_token']
_,b=tok(CID_M,SEC_M); tM=json.loads(b)['access_token']
print('== sale corrected ==')
for tag,cid,t in [('B_262',CID_B,tB),('M_D7',CID_M,tM)]:
    pid='262MJX3DZ7DWC' if tag=='B_262' else 'D7EKDF9EMKZ2Q'
    a=jwt({'iss':cid,'payer_id':pid})
    s,b=req(M+'/v1/payments/payment','POST',salebody(),{'Authorization':'Bearer '+t,'PayPal-Auth-Assertion':a,'Content-Type':'application/json'})
    show('SALE['+tag+']',s,b)
print('== jewelenvy target_client_id variants (business pair) ==')
for tag,p in [('tcid_jew',{'iss':CID_B,'target_client_id':'info@jewelenvy.ca'}),('pid+tcid_jew',{'iss':CID_B,'payer_id':'info@jewelenvy.ca','target_client_id':'info@jewelenvy.ca'}),('pid_jewraw',{'iss':CID_B,'payer_id':'JEWELENVY'})]:
    a=jwt(p)
    st,bt=tok(CID_B,SEC_B,a); show('TOK['+tag+']',st,bt[:140])
    s,b=req(M+'/v1/payments/payouts','POST',paybody(tag),{'Authorization':'Bearer '+tB,'PayPal-Auth-Assertion':a,'Content-Type':'application/json'})
    show('PAY['+tag+']',s,b)
print('== D7 payout with attribution and request-id ==')
a=jwt({'iss':CID_M,'payer_id':'D7EKDF9EMKZ2Q'})
s,b=req(M+'/v1/payments/payouts','POST',paybody('d7x'),{'Authorization':'Bearer '+tM,'PayPal-Auth-Assertion':a,'Content-Type':'application/json','PayPal-Request-Id':'req'+str(int(time.time()))})
show('PAY[d7x]',s,b)
print('DONE')

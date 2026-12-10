import json,urllib.request,urllib.parse,base64
C='ARm92SyjKEly6og6DIqrf8l78siMo6PTWSUlSOEciGEzEvKztWop_g8O3gDIBsiavP2hgdmisYilaZsl'
S='EAwYDgJE62H2OsngrhLu3U-uctK0s_VFgg4KsJgcwETmwE74PIwYSVPK2QDmgIANynv2D_LExhgva-ed'
def req(u,h=None,d=None):
    r=urllib.request.Request(u,headers=h or {},data=d)
    try:
        with urllib.request.urlopen(r,timeout=40) as f: return f.status,f.read().decode()
    except urllib.error.HTTPError as e: return e.code,e.read().decode()
    except Exception as e: return 0,str(e)
b=base64.b64encode(f"{C}:{S}".encode()).decode()
st,body=req('https://api-m.paypal.com/v1/oauth2/token',{'Authorization':'Basic '+b,'Content-Type':'application/x-www-form-urlencoded'},b'grant_type=client_credentials')
print('TOK',st)
tok=json.loads(body).get('access_token','')
if tok:
    H={'Authorization':'Bearer '+tok,'Content-Type':'application/json'}
    for pid in ['PAYID-NMNHC5I2JK971404L0252445','PAYID-NMNHC6A4MS281755P519591T']:
        st,r=req('https://api-m.paypal.com/v1/payments/payment/'+pid,H)
        print(pid,st,r[:600])
        try:
            j=json.loads(r)
            for l in j.get('links',[]): print('  LINK',l.get('rel'),l.get('href'))
        except Exception: pass

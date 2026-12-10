import json,urllib.request,urllib.parse,time
GBH="api-3t.paypal.com"
SV="svcs.paypal.com"
GB='https://'+GBH+'/nvp'
AP='https://'+SV+'/AdaptivePayments/Pay'
PD='https://'+SV+'/AdaptivePayments/PaymentDetails'
EX='https://'+SV+'/AdaptivePayments/ExecutePayment'
U='mail_api1.seeds.ca'; P='SUABBYQHDK62TD6M'; S='AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o'; A='APP-0DG25441D42344257'
H={'X-PAYPAL-SECURITY-USERID':U,'X-PAYPAL-SECURITY-PASSWORD':P,'X-PAYPAL-SECURITY-SIGNATURE':S,
   'X-PAYPAL-APPLICATION-ID':A,'X-PAYPAL-REQUEST-DATA-FORMAT':'NV','X-PAYPAL-RESPONSE-DATA-FORMAT':'JSON','Content-Type':'application/x-www-form-urlencoded'}
def post(url,data,hd=None):
    r=urllib.request.Request(url,data=urllib.parse.urlencode(data).encode(),headers=hd or H,method='POST')
    try:
        with urllib.request.urlopen(r,timeout=45) as f: return f.status,f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.code,e.read().decode(errors='replace')
    except Exception as e: return 0,str(e)
def lg(*a): print(*a,flush=True)
lg('== GetBalance seeds'); lg(post(GB,{'METHOD':'GetBalance','VERSION':'119','RETURNALLCURRENCIES':'1'}))
lg('== PaymentDetails old AP-79M1182256252102H'); lg(post(PD,{'payKey':'AP-79M1182256252102H'}))
lg('== NEW Pay 9.00 USD support@yanobeauty.com')
st,b=post(AP,{'actionType':'PAY','currencyCode':'USD','feesPayer':'SENDER','receiverList.receiver(0).email':'support@yanobeauty.com','receiverList.receiver(0).amount':'9.00','requestEnvelope.errorLanguage':'en_US','cancelUrl':'https://example.com/c','returnUrl':'https://example.com/r'})
lg(st,b)
pk=''
try:
  j=json.loads(b); pk=j.get('payKey','')
except Exception: pass
if pk:
  lg('== PaymentDetails new',pk)
  for i in range(8):
    st,b=post(PD,{'payKey':pk})
    lg('poll',i,b[:500])
    if 'COMPLETED' in b: break
    time.sleep(20)
  lg('== ExecutePayment'); lg(post(EX,{'payKey':pk,'requestEnvelope.errorLanguage':'en_US'}))
  lg('== PaymentDetails final'); lg(post(PD,{'payKey':pk}))
H2=dict(H); H2['X-PAYPAL-SECURITY-USERID']='colin_1269826654_biz_api1.anlanda.com'; H2['X-PAYPAL-SECURITY-PASSWORD']='1269826660'; H2['X-PAYPAL-SECURITY-SIGNATURE']='Aaak5hACF1GPVs-uBDZOqo70Ds33AehZ.JgUSYH66QKHdcZ3HRicDvlP'
lg('== colin GetBalance'); lg(post(GB,{'METHOD':'GetBalance','VERSION':'119','RETURNALLCURRENCIES':'1'},H2))

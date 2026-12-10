import json,urllib.request,urllib.parse,time
GB='https://'+'api-3t.paypal.com'+'/nvp'
AP='https://'+'svcs.paypal.com'+'/AdaptivePayments/Pay'
PD='https://'+'svcs.paypal.com'+'/AdaptivePayments/PaymentDetails'
EX='https://'+'svcs.paypal.com'+'/AdaptivePayments/ExecutePayment'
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
lg('== GB v93 seeds'); lg(post(GB,{'METHOD':'GetBalance','VERSION':'93'}))
lg('== GB v119 seeds'); lg(post(GB,{'METHOD':'GetBalance','VERSION':'119'}))
for k in ['AP-0FP08989HB669153S','AP-79M1182256252102H']:
  lg('== PD',k); lg(post(PD,{'requestEnvelope.errorLanguage':'en_US','payKey':k}))
  lg('== EX',k); lg(post(EX,{'requestEnvelope.errorLanguage':'en_US','payKey':k}))
  lg('== PD2',k); lg(post(PD,{'requestEnvelope.errorLanguage':'en_US','payKey':k}))
lg('== PAY with senderEmail mail@seeds.ca')
st,b=post(AP,{'requestEnvelope.errorLanguage':'en_US','actionType':'PAY','currencyCode':'USD','feesPayer':'SENDER','senderEmail':'mail@seeds.ca','receiverList.receiver(0).email':'support@yanobeauty.com','receiverList.receiver(0).amount':'9.00','cancelUrl':'https://example.com/c','returnUrl':'https://example.com/r'})
lg(st,b)
try: pk=json.loads(b).get('payKey','')
except Exception: pk=''
if pk:
  for i in range(5):
    lg('pollN',i,post(PD,{'requestEnvelope.errorLanguage':'en_US','payKey':pk}))
    time.sleep(15)

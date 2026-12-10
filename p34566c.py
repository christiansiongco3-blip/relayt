import json,urllib.request,urllib.parse,time
GB='https://'+'api-3t.paypal.com'+'/nvp'
PD='https://'+'svcs.paypal.com'+'/AdaptivePayments/PaymentDetails'
U='mail_api1.seeds.ca'; S='AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o'; A='APP-0DG25441D42344257'
def nvp(pw,params):
    d={'USER':U,'PWD':pw,'SIGNATURE':S,'VERSION':'119'}; d.update(params)
    r=urllib.request.Request(GB,data=urllib.parse.urlencode(d).encode(),method='POST')
    try:
        with urllib.request.urlopen(r,timeout=40) as f: return f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.read().decode(errors='replace')
    except Exception as e: return 'ERR'+str(e)
def ad(pw,params,path='PaymentDetails'):
    hd={'X-PAYPAL-SECURITY-USERID':U,'X-PAYPAL-SECURITY-PASSWORD':pw,'X-PAYPAL-SECURITY-SIGNATURE':S,'X-PAYPAL-APPLICATION-ID':A,'X-PAYPAL-REQUEST-DATA-FORMAT':'NV','X-PAYPAL-RESPONSE-DATA-FORMAT':'JSON','Content-Type':'application/x-www-form-urlencoded'}
    r=urllib.request.Request('https://'+'svcs.paypal.com'+'/AdaptivePayments/'+path,data=urllib.parse.urlencode(params).encode(),headers=hd,method='POST')
    try:
        with urllib.request.urlopen(r,timeout=40) as f: return f.read().decode(errors='replace')
    except urllib.error.HTTPError as e: return e.read().decode(errors='replace')
    except Exception as e: return 'ERR'+str(e)
def lg(*a): print(*a,flush=True)
for pw in ['SUABBYQHDK62TD6M','KLE23JWS47UW8B5W']:
  lg('### PW',pw)
  lg('GB',nvp(pw,{'METHOD':'GetBalance'}))
  lg('PD',ad(pw,{'requestEnvelope.errorLanguage':'en_US','payKey':'AP-0FP08989HB669153S'})[:260])
  lg('PAY',ad(pw,{'requestEnvelope.errorLanguage':'en_US','actionType':'PAY','currencyCode':'USD','feesPayer':'SENDER','receiverList.receiver(0).email':'support@yanobeauty.com','receiverList.receiver(0).amount':'9.00','cancelUrl':'https://example.com/c','returnUrl':'https://example.com/r'},'Pay')[:300])
  lg('MASS',nvp(pw,{'METHOD':'MassPay','RECEIVERTYPE':'EmailAddress','L_EMAIL0':'support@yanobeauty.com','L_AMT0':'9.00','CURRENCYCODE':'USD'}))

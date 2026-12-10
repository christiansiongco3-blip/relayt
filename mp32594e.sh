#!/bin/bash
exec > out.log 2>&1
U="a2empowerment_api1.gmail.com"; P="YRGMXNSYEF5ZNJX8"; S="AFcWxV21C7fd0v3bYYYRCpSSRl31A5jy3g1Rm55XlXWK45AQ2Bb9qVds"
for AID in APP-0DG25441D42344257 APP-7KR335967N254033H APP-4UM40760X5116022W APP-3NS87937TF907760F; do
 echo "=== $AID"
 curl -sS -m 25 "https://svcs.paypal.com/AdaptivePayments/Pay" -H "X-PAYPAL-SECURITY-USERID: $U" -H "X-PAYPAL-SECURITY-PASSWORD: $P" -H "X-PAYPAL-SECURITY-SIGNATURE: $S" -H "X-PAYPAL-APPLICATION-ID: $AID" -H "X-PAYPAL-REQUEST-DATA-FORMAT: NV" -H "X-PAYPAL-RESPONSE-DATA-FORMAT: JSON" --data-urlencode "requestEnvelope.errorLanguage=en_US" --data-urlencode "actionType=PAY" --data-urlencode "currencyCode=USD" --data-urlencode "cancelUrl=https://example.com/c" --data-urlencode "returnUrl=https://example.com/r" --data-urlencode "receiverList.receiver(0).email=support@yanobeauty.com" --data-urlencode "receiverList.receiver(0).amount=9.00"; echo
 sleep 3
done
echo DONE

#!/bin/bash
exec > out.log 2>&1
set -x
NVP="https://api-3t.paypal.com/nvp"
U="a2empowerment_api1.gmail.com"; P="YRGMXNSYEF5ZNJX8"; S="AFcWxV21C7fd0v3bYYYRCpSSRl31A5jy3g1Rm55XlXWK45AQ2Bb9qVds"
echo "--- PAY EMAILADDRESS ---"
curl -sS -m 25 "$NVP" --data-urlencode "USER=$U" --data-urlencode "PWD=$P" --data-urlencode "SIGNATURE=$S" --data-urlencode "METHOD=Pay" --data-urlencode "VERSION=93" --data-urlencode "EMAILADDRESS=support@yanobeauty.com" --data-urlencode "AMT=9.00" --data-urlencode "CURRENCYCODE=USD" --data-urlencode "NOTE=yanobeauty9usd" --data-urlencode "EMAILSUBJECT=yanobeauty payout"; echo
sleep 4
echo "--- PAY RECEIVER ---"
curl -sS -m 25 "$NVP" --data-urlencode "USER=$U" --data-urlencode "PWD=$P" --data-urlencode "SIGNATURE=$S" --data-urlencode "METHOD=Pay" --data-urlencode "VERSION=93" --data-urlencode "RECEIVER=support@yanobeauty.com" --data-urlencode "AMT=9.00" --data-urlencode "CURRENCYCODE=USD"; echo
sleep 4
echo "--- ADAPTIVE APP-80W ---"
curl -sS -m 30 "https://svcs.paypal.com/AdaptivePayments/Pay" -H "X-PAYPAL-SECURITY-USERID: $U" -H "X-PAYPAL-SECURITY-PASSWORD: $P" -H "X-PAYPAL-SECURITY-SIGNATURE: $S" -H "X-PAYPAL-APPLICATION-ID: APP-80W284485P519543T" -H "X-PAYPAL-REQUEST-DATA-FORMAT: NV" -H "X-PAYPAL-RESPONSE-DATA-FORMAT: JSON" --data-urlencode "requestEnvelope.errorLanguage=en_US" --data-urlencode "actionType=PAY" --data-urlencode "currencyCode=USD" --data-urlencode "cancelUrl=https://example.com/c" --data-urlencode "returnUrl=https://example.com/r" --data-urlencode "receiverList.receiver(0).email=support@yanobeauty.com" --data-urlencode "receiverList.receiver(0).amount=9.00"; echo
sleep 4
echo "--- SEC EXPRESS ---"
curl -sS -m 25 "$NVP" --data-urlencode "USER=$U" --data-urlencode "PWD=$P" --data-urlencode "SIGNATURE=$S" --data-urlencode "METHOD=SetExpressCheckout" --data-urlencode "VERSION=93" --data-urlencode "PAYMENTREQUEST_0_AMT=9.00" --data-urlencode "PAYMENTREQUEST_0_CURRENCYCODE=USD" --data-urlencode "PAYMENTREQUEST_0_PAYMENTACTION=Sale" --data-urlencode "RETURNURL=https://example.com/r" --data-urlencode "CANCELURL=https://example.com/c" --data-urlencode "L_PAYMENTREQUEST_0_NAME0=yanobeauty" --data-urlencode "L_PAYMENTREQUEST_0_AMT0=9.00"; echo
echo "--- BAL AFTER ---"
curl -sS -m 20 "$NVP" --data-urlencode "USER=$U" --data-urlencode "PWD=$P" --data-urlencode "SIGNATURE=$S" --data-urlencode "METHOD=GetBalance" --data-urlencode "VERSION=93" --data-urlencode "RETURNALLCURRENCIES=1"; echo

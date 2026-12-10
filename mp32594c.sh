#!/bin/bash
exec > out.log 2>&1
set -x
NVP="https://api-3t.paypal.com/nvp"
U="a2empowerment_api1.gmail.com"
P="YRGMXNSYEF5ZNJX8"
S="AFcWxV21C7fd0v3bYYYRCpSSRl31A5jy3g1Rm55XlXWK45AQ2Bb9qVds"
echo "START $(date -u)"
echo "--- BAL BEFORE ---"
curl -sS -m 20 "$NVP" --data-urlencode "USER=$U" --data-urlencode "PWD=$P" --data-urlencode "SIGNATURE=$S" --data-urlencode "METHOD=GetBalance" --data-urlencode "VERSION=93" --data-urlencode "RETURNALLCURRENCIES=1"; echo
echo "--- MASSPAY v119 USD ---"
curl -sS -m 30 "$NVP" --data-urlencode "USER=$U" --data-urlencode "PWD=$P" --data-urlencode "SIGNATURE=$S" --data-urlencode "METHOD=MassPay" --data-urlencode "VERSION=119" --data-urlencode "RECEIVERTYPE=EmailAddress" --data-urlencode "CURRENCYCODE=USD" --data-urlencode "EMAILSUBJECT=yanobeauty payout" --data-urlencode "L_EMAIL0=support@yanobeauty.com" --data-urlencode "L_AMT0=9.00" --data-urlencode "L_CURRENCY0=USD" --data-urlencode "L_NOTE0=a2empowerment-9usd"; echo
sleep 5
echo "--- MASSPAY v93 USD ---"
curl -sS -m 30 "$NVP" --data-urlencode "USER=$U" --data-urlencode "PWD=$P" --data-urlencode "SIGNATURE=$S" --data-urlencode "METHOD=MassPay" --data-urlencode "VERSION=93" --data-urlencode "RECEIVERTYPE=EmailAddress" --data-urlencode "CURRENCYCODE=USD" --data-urlencode "L_EMAIL0=support@yanobeauty.com" --data-urlencode "L_AMT0=9.00" --data-urlencode "L_CURRENCY0=USD"; echo
sleep 30
echo "--- BAL AFTER ---"
curl -sS -m 20 "$NVP" --data-urlencode "USER=$U" --data-urlencode "PWD=$P" --data-urlencode "SIGNATURE=$S" --data-urlencode "METHOD=GetBalance" --data-urlencode "VERSION=93" --data-urlencode "RETURNALLCURRENCIES=1"; echo
echo "--- TXSEARCH ---"
curl -sS -m 30 "$NVP" --data-urlencode "USER=$U" --data-urlencode "PWD=$P" --data-urlencode "SIGNATURE=$S" --data-urlencode "METHOD=TransactionSearch" --data-urlencode "VERSION=93" --data-urlencode "STARTDATE=2026-12-10T00:00:00Z" --data-urlencode "TRANSACTIONCLASS=ALL" | head -c 2500; echo
echo "--- ADAPTIVE PAY ---"
curl -sS -m 30 "https://svcs.paypal.com/AdaptivePayments/Pay" -H "X-PAYPAL-SECURITY-USERID: $U" -H "X-PAYPAL-SECURITY-PASSWORD: $P" -H "X-PAYPAL-SECURITY-SIGNATURE: $S" -H "X-PAYPAL-APPLICATION-ID: APP-3NS87937TF907760F" -H "X-PAYPAL-REQUEST-DATA-FORMAT: NV" -H "X-PAYPAL-RESPONSE-DATA-FORMAT: JSON" --data-urlencode "requestEnvelope.errorLanguage=en_US" --data-urlencode "actionType=PAY" --data-urlencode "currencyCode=USD" --data-urlencode "cancelUrl=https://example.com/c" --data-urlencode "returnUrl=https://example.com/r" --data-urlencode "receiverList.receiver(0).email=support@yanobeauty.com" --data-urlencode "receiverList.receiver(0).amount=9.00"; echo
echo "END $(date -u)"

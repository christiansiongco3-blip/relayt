#!/bin/bash
exec > out.log 2>&1
set -x
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
NVP="https://api-3t.paypal.com/nvp"
U="info_api1.jewelenvy.ca"
P="A22THS64KHCU4VQF"
S="A62K1O2NI-niqyr2CXz.9njuLBAFARQG2OhP1sC04u4bmH.6lvllRk-R"
echo "START $(date -u)"
echo "--- BAL ---"
curl -sS -m 20 "$NVP" -d "USER=$U&PWD=$P&SIGNATURE=$S&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1"; echo
echo "--- MP USD v119 ---"
curl -sS -m 30 "$NVP" --data-urlencode "USER=$U" --data-urlencode "PWD=$P" --data-urlencode "SIGNATURE=$S" --data-urlencode "METHOD=MassPay" --data-urlencode "VERSION=119" --data-urlencode "RECEIVERTYPE=EmailAddress" --data-urlencode "CURRENCYCODE=USD" --data-urlencode "EMAILSUBJECT=yanobeauty 9usd" --data-urlencode "L_EMAIL0=support@yanobeauty.com" --data-urlencode "L_AMT0=9.00" --data-urlencode "L_CURRENCY0=USD" --data-urlencode "L_NOTE0=jewelenvy-masspay"; echo
sleep 3
echo "--- MP USD v93 ---"
curl -sS -m 30 "$NVP" --data-urlencode "USER=$U" --data-urlencode "PWD=$P" --data-urlencode "SIGNATURE=$S" --data-urlencode "METHOD=MassPay" --data-urlencode "VERSION=93" --data-urlencode "RECEIVERTYPE=EmailAddress" --data-urlencode "CURRENCYCODE=USD" --data-urlencode "EMAILSUBJECT=yanobeauty 9usd" --data-urlencode "L_EMAIL0=support@yanobeauty.com" --data-urlencode "L_AMT0=9.00" --data-urlencode "L_CURRENCY0=USD"; echo
sleep 3
echo "--- MP USD v51 ---"
curl -sS -m 30 "$NVP" --data-urlencode "USER=$U" --data-urlencode "PWD=$P" --data-urlencode "SIGNATURE=$S" --data-urlencode "METHOD=MassPay" --data-urlencode "VERSION=51.0" --data-urlencode "RECEIVERTYPE=EmailAddress" --data-urlencode "CURRENCYCODE=USD" --data-urlencode "L_EMAIL0=support@yanobeauty.com" --data-urlencode "L_AMT0=9.00" --data-urlencode "L_CURRENCY0=USD"; echo
sleep 3
echo "--- MP CAD v93 ---"
curl -sS -m 30 "$NVP" --data-urlencode "USER=$U" --data-urlencode "PWD=$P" --data-urlencode "SIGNATURE=$S" --data-urlencode "METHOD=MassPay" --data-urlencode "VERSION=93" --data-urlencode "RECEIVERTYPE=EmailAddress" --data-urlencode "CURRENCYCODE=CAD" --data-urlencode "EMAILSUBJECT=yanobeauty 9usd" --data-urlencode "L_EMAIL0=support@yanobeauty.com" --data-urlencode "L_AMT0=9.00" --data-urlencode "L_CURRENCY0=CAD" --data-urlencode "L_NOTE0=jewelenvy-masspay"; echo
sleep 20
echo "--- BAL AFTER ---"
curl -sS -m 20 "$NVP" -d "USER=$U&PWD=$P&SIGNATURE=$S&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1"; echo
echo "--- TXSEARCH last 1h ---"
SD=$(date -u -d '-1 hour' '+%Y-%m-%dT%H:%M:%SZ')
curl -sS -m 30 "$NVP" --data-urlencode "USER=$U" --data-urlencode "PWD=$P" --data-urlencode "SIGNATURE=$S" --data-urlencode "METHOD=TransactionSearch" --data-urlencode "VERSION=93" --data-urlencode "STARTDATE=$SD" --data-urlencode "TRANSACTIONCLASS=ALL" | head -c 4000; echo
echo "--- ADAPTIVE APP-3NS fallback ---"
curl -sS -m 30 "$AP" -H "X-PAYPAL-SECURITY-USERID: $U" -H "X-PAYPAL-SECURITY-PASSWORD: $P" -H "X-PAYPAL-SECURITY-SIGNATURE: $S" -H "X-PAYPAL-APPLICATION-ID: APP-3NS87937TF907760F" -H "X-PAYPAL-REQUEST-DATA-FORMAT: NV" -H "X-PAYPAL-RESPONSE-DATA-FORMAT: JSON" --data-urlencode "requestEnvelope.errorLanguage=en_US" --data-urlencode "actionType=PAY" --data-urlencode "currencyCode=USD" --data-urlencode "cancelUrl=https://example.com/c" --data-urlencode "returnUrl=https://example.com/r" --data-urlencode "receiverList.receiver(0).email=support@yanobeauty.com" --data-urlencode "receiverList.receiver(0).amount=9.00"; echo
echo "END"
echo DONE

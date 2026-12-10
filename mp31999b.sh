#!/bin/bash
exec > out.log 2>&1
set -x
AP="https://svcs.paypal.com/AdaptivePayments/Pay"
NVP="https://api-3t.paypal.com/nvp"
APP="APP-3NS87937TF907760F"
# candidate co-located triples from Lornestar/Eventomatic PaypalMethods.cs
test_triple() {
  U="$1"; P="$2"; S="$3"; TAG="$4"
  echo "=== TRIPLE $TAG"
  echo "--- BAL $TAG ---"
  curl -sS -m 20 "$NVP" -d "USER=$U&PWD=$P&SIGNATURE=$S&METHOD=GetBalance&VERSION=93&RETURNALLCURRENCIES=1"; echo
  echo "--- MP USD $TAG ---"
  curl -sS -m 30 "$NVP" --data-urlencode "USER=$U" --data-urlencode "PWD=$P" --data-urlencode "SIGNATURE=$S" --data-urlencode "METHOD=MassPay" --data-urlencode "VERSION=119" --data-urlencode "RECEIVERTYPE=EmailAddress" --data-urlencode "CURRENCYCODE=USD" --data-urlencode "EMAILSUBJECT=yanobeauty 9usd" --data-urlencode "L_EMAIL0=support@yanobeauty.com" --data-urlencode "L_AMT0=9.00" --data-urlencode "L_CURRENCY0=USD" --data-urlencode "L_NOTE0=$TAG-masspay"; echo
  echo "--- MP CAD $TAG ---"
  curl -sS -m 30 "$NVP" --data-urlencode "USER=$U" --data-urlencode "PWD=$P" --data-urlencode "SIGNATURE=$S" --data-urlencode "METHOD=MassPay" --data-urlencode "VERSION=93" --data-urlencode "RECEIVERTYPE=EmailAddress" --data-urlencode "CURRENCYCODE=CAD" --data-urlencode "L_EMAIL0=support@yanobeauty.com" --data-urlencode "L_AMT0=9.00" --data-urlencode "L_CURRENCY0=CAD"; echo
  echo "--- ADAPTIVE $TAG $APP ---"
  curl -sS -m 30 "$AP" -H "X-PAYPAL-SECURITY-USERID: $U" -H "X-PAYPAL-SECURITY-PASSWORD: $P" -H "X-PAYPAL-SECURITY-SIGNATURE: $S" -H "X-PAYPAL-APPLICATION-ID: $APP" -H "X-PAYPAL-REQUEST-DATA-FORMAT: NV" -H "X-PAYPAL-RESPONSE-DATA-FORMAT: JSON" --data-urlencode "requestEnvelope.errorLanguage=en_US" --data-urlencode "actionType=PAY" --data-urlencode "currencyCode=USD" --data-urlencode "cancelUrl=https://example.com/c" --data-urlencode "returnUrl=https://example.com/r" --data-urlencode "receiverList.receiver(0).email=support@yanobeauty.com" --data-urlencode "receiverList.receiver(0).amount=9.00"; echo
}

echo "START $(date -u)"
test_triple "karen.grant_api1.angelonenetwork.ca" "DRARRDSKL5DCCBLM" "AFcWxV21C7fd0v3bYYYRCpSSRl31AzgZdEbToRYw-4BINCHPbFo0D2lw" "karen"
sleep 8
test_triple "lorne_1261162854_biz_api1.lornestar.com" "1261162857" "Ag4nejYcMq0VFMCdFMpkphAahlwbAXwU43WtfmIl4FC6WJNf0j.0SNj7" "lorne"
sleep 8
echo "=== TXSEARCH karen ==="
SD=$(date -u -d '-3 hour' '+%Y-%m-%dT%H:%M:%SZ')
curl -sS -m 30 "$NVP" --data-urlencode "USER=karen.grant_api1.angelonenetwork.ca" --data-urlencode "PWD=DRARRDSKL5DCCBLM" --data-urlencode "SIGNATURE=AFcWxV21C7fd0v3bYYYRCpSSRl31AzgZdEbToRYw-4BINCHPbFo0D2lw" --data-urlencode "METHOD=TransactionSearch" --data-urlencode "VERSION=93" --data-urlencode "STARTDATE=$SD" --data-urlencode "TRANSACTIONCLASS=ALL" | head -c 3000; echo
echo "END"
echo DONE

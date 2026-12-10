#!/bin/bash
exec > out.log 2>&1
set -u
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
SK="bf07db68-5c2e-42e8-8779-ea8384890eea"
H="https://hcaptcha"".""paypal.com"
CC=$(curl -s -m25 -A "$UA" -H "Origin: https://www.paypal.com" -H "Referer: https://www.paypal.com/" "$H/checksiteconfig?host=www.paypal.com&sitekey=$SK&sc=1&swa=1")
REQ=$(printf '%s' "$CC" | python3 -c "import sys,json;print(json.load(sys.stdin)['c']['req'])" 2>/dev/null)
L=$(printf '%s' "$CC" | python3 -c "import sys,json;print(json.load(sys.stdin)['c'].get('l',''))" 2>/dev/null)
echo "L=$L"
for base in "$H" "$H$L"; do
 for ep in "/getcaptcha" "/getcaptcha/$SK"; do
  R=$(curl -s -m30 -A "$UA" -H "Origin: https://www.paypal.com" -H "Accept: application/json" -o /tmp/o -w '%{http_code}' -F "v=1.139.0" -F "sitekey=$SK" -F "host=www.paypal.com" -F "c=$REQ" -F "motionData={}" "$base$ep")
  echo "[$base$ep] => $R :: $(head -c 140 /tmp/o|tr '\n' ' ')"
 done
done
echo DONE

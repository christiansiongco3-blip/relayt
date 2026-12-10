#!/bin/bash
exec > out.log 2>&1
set -u
UA="Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1"
SK="bf07db68-5c2e-42e8-8779-ea8384890eea"
H="https://hcaptcha"".""paypal.com"
CC=$(curl -s -m25 -A "$UA" -H "Origin: https://www.paypal.com" "$H/checksiteconfig?host=www.paypal.com&sitekey=$SK&sc=1&swa=1")
REQ=$(printf '%s' "$CC" | python3 -c "import sys,json;print(json.load(sys.stdin)['c']['req'])" 2>/dev/null)
try(){ local url="$1" mode="$2"
 if [ "$mode" = F ]; then
   R=$(curl -s -m30 -A "$UA" -H "Origin: https://www.paypal.com" -o /tmp/o -w '%{http_code}' -F "v=1.139.0" -F "sitekey=$SK" -F "host=www.paypal.com" -F "c=$REQ" "$url")
 else
   R=$(curl -s -m30 -A "$UA" -H "Origin: https://www.paypal.com" -o /tmp/o -w '%{http_code}' -X POST "$url" --data-urlencode "v=1.139.0" --data-urlencode "sitekey=$SK" --data-urlencode "host=www.paypal.com" --data-urlencode "c=$REQ")
 fi
 echo "TRY $mode $url => $R :: $(head -c 160 /tmp/o|tr '\n' ' ')"
}
try "$H/getcaptcha/" U
try "$H/getcaptcha?swa=1" U
try "$H/getcaptcha" F
try "https://hcaptcha"".""paypal.com/getcaptcha?sc=1&swa=1" F
echo DONE

#!/bin/bash
exec > out.log 2>&1
set -u
UA="Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1"
SK="bf07db68-5c2e-42e8-8779-ea8384890eea"
H="https://hcaptcha"".""paypal.com"
CC=$(curl -s -m25 -A "$UA" -H "Origin: https://www.paypal.com" "$H/checksiteconfig?host=www.paypal.com&sitekey=$SK&sc=1&swa=1")
echo "CC len=${#CC}"
echo "$CC" | python3 -c "import sys,json;d=json.load(sys.stdin);print('pass',d.get('pass'),'type',d.get('c',{}).get('type'))" 2>&1
REQ=$(printf '%s' "$CC" | python3 -c "import sys,json;print(json.load(sys.stdin)['c']['req'])" 2>/dev/null)
echo "REQlen=${#REQ}"
G=$(curl -s -m30 -A "$UA" -H "Origin: https://www.paypal.com" -J -o /tmp/g.bin -w '%{http_code}' -X POST "$H/getcaptcha" --data-urlencode "v=1.139.0" --data-urlencode "sitekey=$SK" --data-urlencode "host=www.paypal.com" --data-urlencode "c=$REQ")
echo "GETCAPTCHA http=$G"
head -c 500 /tmp/g.bin | python3 -c "import sys;d=sys.stdin.buffer.read();print(d[:500])" 2>&1
echo DONE

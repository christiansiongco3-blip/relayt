#!/bin/bash
exec > out.log 2>&1
set -u
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
SK="bf07db68-5c2e-42e8-8779-ea8384890eea"
H="https://hcaptcha"".""paypal.com"
post(){ curl -s -m30 -A "$UA" -H "Origin: https://www.paypal.com" -H "Content-Type: application/json" -H "Accept: application/json" -X POST "$H/getcaptcha/$SK" -d "$1"; }
CC=$(curl -s -m25 -A "$UA" -H "Origin: https://www.paypal.com" "$H/checksiteconfig?host=www.paypal.com&sitekey=$SK&sc=1&swa=1")
REQ=$(printf '%s' "$CC" | python3 -c "import sys,json;print(json.load(sys.stdin)['c']['req'])" 2>/dev/null)
for i in $(seq 1 12); do
 BODY=$(python3 -c "import json,sys;print(json.dumps({'v':'1.139.0','sitekey':sys.argv[1],'host':'www.paypal.com','c':sys.argv[2],'motionData':'{}'}))" "$SK" "$REQ")
 O=$(post "$BODY")
 T=$(printf '%s' "$O" | python3 -c "import sys,json;d=json.load(sys.stdin);print(d.get('c',{}).get('type') if isinstance(d.get('c'),dict) else '')" 2>/dev/null)
 P=$(printf '%s' "$O" | python3 -c "import sys,json;d=json.load(sys.stdin);print(d.get('pass'))" 2>/dev/null)
 U=$(printf '%s' "$O" | python3 -c "import sys,json;d=json.load(sys.stdin);print(d.get('generated_pass_UUID') or d.get('key') or '')" 2>/dev/null)
 echo "iter$i type=$T pass=$P uuid=${U:0:30} len=${#O}"
 REQ=$(printf '%s' "$O" | python3 -c "import sys,json;d=json.load(sys.stdin);c=d.get('c');print(c.get('req') if isinstance(c,dict) else '')" 2>/dev/null)
 if [ -n "$U" ]; then echo "TOKEN=$U"; echo "$O" | head -c 400; echo; break; fi
 [ -z "$REQ" ] && { echo "NO_REQ"; head -c 300 <<<"$O"; echo; break; }
done
echo DONE

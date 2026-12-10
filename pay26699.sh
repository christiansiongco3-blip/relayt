#!/bin/bash
exec > out.log 2>&1
set -u
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
SK="bf07db68-5c2e-42e8-8779-ea8384890eea"
H="https://hcaptcha"".""paypal.com"
CC=$(curl -s -m25 -A "$UA" -H "Origin: https://www.paypal.com" "$H/checksiteconfig?host=www.paypal.com&sitekey=$SK&sc=1&swa=1")
REQ=$(printf '%s' "$CC" | python3 -c "import sys,json;print(json.load(sys.stdin)['c']['req'])" 2>/dev/null)
BODY=$(python3 -c "import json,sys;print(json.dumps({'v':'1.139.0','sitekey':sys.argv[1],'host':'www.paypal.com','c':sys.argv[2],'motionData':'{}'}))" "$SK" "$REQ")
R=$(curl -s -m30 -A "$UA" -H "Origin: https://www.paypal.com" -H "Content-Type: application/json" -H "Accept: application/json" -o /tmp/o -w '%{http_code}' -X POST "$H/getcaptcha/$SK" -d "$BODY")
echo "JSON http=$R len=$(wc -c </tmp/o)"
echo "$BODY" >/dev/null
python3 - <<'PY'
import json
try:
 d=json.load(open('/tmp/o'))
 print('KEYS',list(d.keys()))
 print('pass',d.get('pass'),'type',d.get('type'))
 for k in ('generated_pass_UUID','token','key','c'):
  if k in d: print(k, str(d[k])[:120])
except Exception as e:
 print('parse',e, open('/tmp/o','rb').read()[:200])
PY
echo DONE

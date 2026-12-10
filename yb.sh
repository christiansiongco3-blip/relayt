#!/bin/bash
exec > out.log 2>&1
set -u
B=https://yanobeauty.myshopify.com
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'
echo "=== redirect map ==="
for p in "" robots.txt sitemap.xml cart.js; do
  echo "-- $p"; curl -sS -m 25 -A "$UA" -o /dev/null -D - "$B/$p" 2>&1 | grep -iE '^(HTTP/|location:)' | head -4
done
echo "=== follow ==="
curl -sS -L -m 30 -A "$UA" "$B/" -D h_root.txt -o root.html -w 'root HTTP=%{http_code} final=%{url_effective} size=%{size_download}\n'
curl -sS -L -m 30 -A "$UA" "$B/cart.js" -o p_cart.js -w 'cart HTTP=%{http_code} final=%{url_effective} size=%{size_download}\n'
curl -sS -L -m 30 -A "$UA" "$B/robots.txt" -o p_robots.txt -w 'robots HTTP=%{http_code} size=%{size_download}\n'
curl -sS -L -m 30 -A "$UA" "$B/sitemap.xml" -o p_sitemap.xml -w 'sitemap HTTP=%{http_code} size=%{size_download}\n'
echo "== robots =="; head -40 p_robots.txt 2>/dev/null
echo "== cart =="; head -c 400 p_cart.js
echo "== html config =="; grep -aoiE '<title>[^<]*|Shopify\.[A-Za-z.]+|"shopId":[0-9]+|"permanent_domain":"[^"]*"|"paymentSettings":\{[^}]{0,250}|"country":"[^"]*"|"currency":"[^"]*"' root.html 2>/dev/null | head -20
grep -oE 'https?://[^"'"'"' ]+\.js[^"'"'"' <]*' root.html | sort -u > assets.txt
grep -oE '"[^"]*\.js[^"]*"' root.html | tr -d '"' | sort -u >> assets.txt
sort -u assets.txt -o assets.txt
echo "== assets =="; wc -l assets.txt; head -60 assets.txt
i=0
while read -r a; do
  i=$((i+1)); [ $i -gt 80 ] && break
  case "$a" in http*) u="$a";; /*) u="https://yanobeauty.myshopify.com$a";; *) u="https://yanobeauty.myshopify.com/$a";; esac
  curl -sS -L -m 30 -A "$UA" "$u" -o "a_$i.js" -w "asset HTTP=%{http_code} final=%{url_effective} size=%{size_download}\n"
done < assets.txt
echo "=== GREP PAYPAL/PSP ==="
grep -aoiE 'paypal[a-z._/]{0,40}|client_id["'"'"':= ]{0,4}[A-Za-z0-9_-]{10,}|client_secret["'"'"':= ]{0,4}[A-Za-z0-9_-]{10,}|pk_live_[A-Za-z0-9]+|pk_test_[A-Za-z0-9]+|sk_live_[A-Za-z0-9]+|merchant[_-]?id["'"'"':= ]{0,4}[A-Za-z0-9_.-]{4,}|paypalobjects\.com[^"'"'"' <]*' root.html a_*.js p_cart.js 2>/dev/null | sort -u | head -150

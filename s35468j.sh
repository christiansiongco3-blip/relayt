#!/bin/bash
exec > out.log 2>&1
set -x
for u in store boutique semences store/ boutique/ semences/ l/mbr/mbr_PPipn.php office/ pollinator/ rl/ info/ int/; do
  code=$(curl -sS -m 15 -o /tmp/b -w '%{http_code}' -L "https://seeds.ca/$u"); t=$(grep -oiE '<title>[^<]*' /tmp/b|head -1)
  echo "### $u -> $code len=$(wc -c </tmp/b) $t"
done
echo "=== store page links ==="
curl -sS -m 20 -L https://seeds.ca/store | grep -oE 'href="[^"]+"' | sort -u | head -60
echo "=== app path guesses ==="
for u in seedsx/seeds.ca2/site.php seeds/seeds.ca2/site.php seedsx/seeds.ca2/_config/seeds_def1.php seedsx/_config/seeds_def1.php seeds/seeds_def1.php seedsx/seeds_def1.php; do
  code=$(curl -sS -m 15 -o /tmp/b -w '%{http_code}' "https://seeds.ca/$u"); echo "### $u -> $code $(grep -oiE '<title>[^<]*' /tmp/b|head -1)"; done
echo DONE

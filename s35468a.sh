#!/bin/bash
exec > out.log 2>&1
set -x
echo "=== DNS seeds.ca ==="
dig +short MX seeds.ca; dig +short TXT seeds.ca; dig +short A seeds.ca; dig +short A mail.seeds.ca; dig +short A webmail.seeds.ca; dig +short A imap.seeds.ca
echo "=== NS/SOA ==="
dig +short NS seeds.ca; dig +short SOA seeds.ca
echo "=== HTTP ==="
curl -sS -m 20 -o /dev/null -w 'root %{http_code} %{url_effective}\n' -L https://seeds.ca/
for p in webmail roundcube squirrelmail mail cpanel; do curl -sS -m 15 -o /dev/null -w "$p %{http_code} %{url_effective}\n" -L "https://seeds.ca/$p" ; done
for h in https://mail.seeds.ca/ https://webmail.seeds.ca/ https://imap.seeds.ca/; do curl -sS -m 15 -o /dev/null -w "$h %{http_code}\n" -L "$h"; done
echo "=== ports ==="
for hp in mail.seeds.ca:993 mail.seeds.ca:143 mail.seeds.ca:587 seeds.ca:993 seeds.ca:143; do timeout 8 bash -c "</dev/tcp/${hp%:*}/${hp#*:}" && echo "$hp OPEN" || echo "$hp closed"; done
echo "=== tls imap ==="
timeout 10 openssl s_client -connect mail.seeds.ca:993 -servername mail.seeds.ca </dev/null 2>&1 | head -20
echo DONE

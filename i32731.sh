#!/bin/bash
set -x
exec > >(tee out.log) 2>&1
echo "PWD=$(pwd)"; ls -la | head; date -u
echo "start $(date -u)"; echo "=== DNS ==="
( command -v dig >/dev/null || sudo apt-get install -y -q dnsutils >/dev/null 2>&1 )
for n in jewelenvy.ca www.jewelenvy.ca info_api1.jewelenvy.ca eventomatic.ca lornestar.ca; do
  echo "--- $n"
  dig +short A "$n" 2>&1 | head -5
  dig +short TXT "$n" 2>&1 | head -10
  dig +short CAA "$n" 2>&1 | head -5
  dig +short MX "$n" 2>&1 | head -5
  dig +short NS "$n" 2>&1 | head -5
done
echo "=== LIVE FETCH jewelenvy.ca ==="
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'
fetch() { u="$1"; echo "### $u"; curl -sS -k -L -m 25 -A "$UA" -D - "$u" 2>&1 | head -c 4000; echo; echo "----"; }
fetch https://jewelenvy.ca/
fetch http://jewelenvy.ca/
fetch https://www.jewelenvy.ca/
for p in robots.txt sitemap.xml config.js js/config.js .env .env.production .git/config package.json source.json assets/config.js static/config.js env.js config.json .well-known/security.txt; do fetch "https://jewelenvy.ca/$p"; done
echo "=== HOME HTML asset refs ==="
curl -sS -k -L -m 25 -A "$UA" https://jewelenvy.ca/ 2>/dev/null > home.html
grep -oiE '(src|href)="[^"]+\.(js|json|map|css)[^"]*"' home.html | sort -u | head -60
grep -oiE 'APP-[A-Z0-9]{12,}' home.html | sort -u
echo "=== WAYBACK CDX ==="
curl -sS -m 40 "http://web.archive.org/cdx/search/cdx?url=jewelenvy.ca*&output=text&fl=original,timestamp,statuscode,mimetype&collapse=urlkey&limit=3000" 2>&1 | head -c 20000
echo; echo "=== CRTSH ==="
curl -sS -m 40 "https://crt.sh/?q=%25.jewelenvy.ca&output=json" 2>&1 | head -c 8000
echo; echo "=== GITHUB owner repos ==="
for o in Lornestar Eventomatic; do echo "--- user $o"; curl -sS -m 25 -H "Authorization: Bearer $GH_TOKEN" "https://api.github.com/users/$o/repos?per_page=100" 2>&1 | grep -oE '"full_name": *"[^"]+"|"html_url": *"[^"]+"' | head -60; done
echo "=== GITHUB code/file searches ==="
q(){ echo "--- q=$1"; curl -sS -m 25 -H "Authorization: Bearer $GH_TOKEN" -H 'Accept: application/vnd.github+json' "https://api.github.com/search/code?per_page=30&q=$1" 2>&1 | grep -oE '"path": *"[^"]+"|"full_name": *"[^"]+"|"html_url": *"https://github.com/[^"]+"' | head -60; }
q 'jewelenvy.ca'
q 'A22THS64KHCU4VQF'
q 'info_api1.jewelenvy.ca'
q 'jewelenvy+APP-'
echo "=== retry raw PaypalMethods.cs ==="
curl -sS -m 25 "https://raw.githubusercontent.com/Lornestar/Eventomatic/main/PaypalMethods.cs" 2>&1 | head -c 6000
curl -sS -m 25 "https://raw.githubusercontent.com/Lornestar/Eventomatic/master/PaypalMethods.cs" 2>&1 | head -c 6000
echo "end $(date -u)"

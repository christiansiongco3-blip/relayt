#!/bin/bash
set -u
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
OUT=out.log; : > "$OUT"
say(){ echo "$@" | tee -a "$OUT"; }
P=com.coupang.mobile
urls=(
 "https://apkcombo.com/coupang/$P/"
 "https://apkcombo.com/$P/"
 "https://apk.support/download-app/$P"
 "https://apksos.com/download-app/$P"
 "https://apkgk.com/$P"
 "https://apkmonk.com/app/$P/"
 "https://coupang.en.uptodown.com/android"
 "https://apkpure.net/coupang/$P"
 "https://apkpure.com/coupang/$P"
)
for u in "${urls[@]}"; do
  f="/tmp/pg_$(echo "$u" | md5sum | cut -c1-8).html"
  code=$(curl -sSL -m 45 -A "$UA" -o "$f" -w '%{http_code}' "$u" 2>>"$OUT")
  say "== $code $(stat -c%s "$f" 2>/dev/null) $u"
  echo "### PAGE $u" >> "page_$P.txt"
  head -c 40000 "$f" >> "page_$P.txt" 2>/dev/null
  echo >> "page_$P.txt"
  grep -oE '(https?:)?//[^"'"'"' <>]*\.(apk|xapk)[^"'"'"' <>]*' "$f" 2>/dev/null | sort -u | head -10 | sed "s|^|   APKURL: |" | tee -a "$OUT"
done
gzip -c "page_$P.txt" > "pg_$P.txt.gz" 2>/dev/null; ls -la "pg_$P.txt.gz"

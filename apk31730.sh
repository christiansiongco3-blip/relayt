#!/bin/bash
set -u
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0 Safari/537.36'
OUT=out.log; : > "$OUT"; say(){ echo "$@"|tee -a "$OUT"; }
say "=== PART A: discover delivery slug ==="
for slug in coupang-flex-delivery coupang-delivery coupangflex coupang-flex flex-delivery coupang-delivery-driver; do
  for host in "https://${slug}.en.uptodown.com/android" "https://${slug}.uptodown.com/android"; do
    code=$(curl -sSL -m 25 -A "$UA" -o /tmp/p.html -w '%{http_code}' "$host" 2>>"$OUT"); sz=$(stat -c%s /tmp/p.html 2>/dev/null)
    pk=$(grep -aoE 'data-file-id="[0-9]+"' /tmp/p.html 2>/dev/null|head -1)
    say "  $code $sz $host $pk"
  done
done
say "=== PART B: uptodown download endpoint probe (main app id 1248789139) ==="
base="https://coupang.en.uptodown.com/android"; FID=1248789139
curl -sSL -m 30 -A "$UA" -c /tmp/cj "$base" -o /dev/null 2>>"$OUT"
for m in "POST $base/post-download/$FID" "POST $base/download/$FID/xhr" "POST $base/download/$FID" "GET $base/download/$FID?ajax=1"; do
  meth=${m%% *}; u=${m#* }; o=/tmp/r.out
  code=$(curl -sSL -m 40 -A "$UA" -b /tmp/cj -c /tmp/cj -H "Referer: $base/download/$FID" -H 'X-Requested-With: XMLHttpRequest' -H 'Content-Type: application/x-www-form-urlencoded' -X "$meth" --data 'data=1' -o "$o" -w '%{http_code}' "$u" 2>>"$OUT")
  say "  $meth $u http=$code size=$(stat -c%s "$o" 2>/dev/null) head=$(head -c 160 "$o"|tr -d '\n')"
  grep -aoE 'https://[a-z0-9.]*uptodown\.com/dwn/[^"'"'"' <>\\]+' "$o" 2>/dev/null | head -2 | tee -a "$OUT"
done
cp out.log res_dlprobe.log 2>/dev/null||true

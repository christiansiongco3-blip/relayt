#!/bin/bash
set -u
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
OUT=out.log; : > "$OUT"
say(){ echo "$@" | tee -a "$OUT"; }
P="${1:-com.coupang.mobile}"
SLUG="${2:-coupang}"
d="/tmp/apk_$P"; mkdir -p "$d"; got=""
base="https://${SLUG}.en.uptodown.com/android"; CJ="$d/cj.txt"
curl -sSL -m 45 -A "$UA" -c "$CJ" "$base" -o "$d/p.html" 2>>"$OUT"
say "page=$(stat -c%s "$d/p.html" 2>/dev/null)"
ids=$( { grep -oE 'data-file-id="[0-9]+"' "$d/p.html"; grep -oE 'data-version-id="[0-9]+"' "$d/p.html"; } 2>/dev/null | grep -oE '[0-9]+' | sort -u )
say "ids=$(echo $ids | tr '\n' ' ')"
tryurl(){ # u referer
  local u="$1" ref="$2" code sz
  code=$(curl -sSL -m 300 -A "$UA" -H "Referer: $ref" -b "$CJ" -o "$d/a.bin" -w '%{http_code}' "$u" 2>>"$OUT"); sz=$(stat -c%s "$d/a.bin" 2>/dev/null)
  say "  file http=$code size=$sz $u"
  if head -c 2 "$d/a.bin" 2>/dev/null|grep -q PK; then got="$d/a.bin"; return 0; fi
  return 1
}
for id in $ids; do
  pg="$base/download/$id"
  # GET page (warm cookies)
  curl -sSL -m 60 -A "$UA" -c "$CJ" -b "$CJ" -H "Referer: $base" "$pg" -o "$d/r.html" 2>>"$OUT"
  say "DLPAGE $pg size=$(stat -c%s "$d/r.html" 2>/dev/null)"
  cp "$d/r.html" "./res_${P}_dlpage.html" 2>/dev/null
  # POST xhr as classic uptodown
  for ep in "$pg" "$pg/"; do
    curl -sSL -m 60 -A "$UA" -c "$CJ" -b "$CJ" -H "Referer: $pg" -H 'X-Requested-With: XMLHttpRequest' -H 'Content-Type: application/x-www-form-urlencoded' --data 'data=1' "$ep" -o "$d/j.json" 2>>"$OUT"
    szj=$(stat -c%s "$d/j.json" 2>/dev/null); say "  XHR $ep size=$szj head=$(head -c 120 "$d/j.json" | tr -d '\n')"
    for x in $(grep -aoE 'https://[a-z0-9.]*uptodown\.com/dwn/[^"'"'"' <>\\]+' "$d/j.json" 2>/dev/null | sort -u | head -3); do
      tryurl "$x" "$ep" && break
    done
    [ -n "$got" ] && break
  done
  [ -n "$got" ] && break
done
cp out.log "./res_${P}_out.log" 2>/dev/null || true
[ -z "$got" ] && { say "FAIL $P"; exit 1; }
say "GOTfile size=$(stat -c%s "$got")"; cp "$got" "./res_${P}.apk"; ls -la "res_${P}.apk"
mkdir -p "$d/x"; ( cd "$d/x" && unzip -oq "$got" 2>>"$OUT" ); say "unzipped $(find "$d/x" -type f|wc -l) files"

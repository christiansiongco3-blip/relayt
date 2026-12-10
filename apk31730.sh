#!/bin/bash
set -u
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
OUT=out.log; : > "$OUT"
say(){ echo "$@" | tee -a "$OUT"; }
P="${1:-com.coupang.mobile}"
SLUG="${2:-coupang}"
d="/tmp/apk_$P"; mkdir -p "$d"; got=""
base="https://${SLUG}.en.uptodown.com/android"
curl -sSL -m 45 -A "$UA" "$base" -o "$d/p.html" 2>>"$OUT"
say "page=$(stat -c%s "$d/p.html" 2>/dev/null)"
ids=$( { grep -oE 'data-file-id="[0-9]+"' "$d/p.html"; grep -oE 'data-version-id="[0-9]+"' "$d/p.html"; } 2>/dev/null | grep -oE '[0-9]+' | sort -u )
say "ids=$ids"
for id in $ids; do
  for path in "download/$id" "download/$id/" "download/$id/x" ; do
    u="$base/$path"
    code=$(curl -sSL -m 120 -A "$UA" -H "Referer: $base" -o "$d/r.bin" -w '%{http_code}' "$u" 2>>"$OUT")
    sz=$(stat -c%s "$d/r.bin" 2>/dev/null)
    magic=$(head -c 4 "$d/r.bin" 2>/dev/null | xxd -p)
    say "TRY $u http=$code size=$sz magic=$magic"
    if head -c 2 "$d/r.bin" 2>/dev/null | grep -q PK; then got="$d/r.bin"; say "GOT via $u"; break 2; fi
    # if html/json, look for dw url
    dw=$(grep -aoE 'https://[a-z0-9.]*uptodown\.com/(dwn|download)/[^"'"'"' <>\\]+' "$d/r.bin" 2>/dev/null | head -3)
    if [ -n "$dw" ]; then say "  found $dw"; for x in $dw; do
        c2=$(curl -sSL -m 300 -A "$UA" -H "Referer: $u" -o "$d/a.bin" -w '%{http_code}' "$x" 2>>"$OUT"); s2=$(stat -c%s "$d/a.bin" 2>/dev/null)
        say "  file http=$c2 size=$s2 $x"; if head -c 2 "$d/a.bin" 2>/dev/null|grep -q PK; then got="$d/a.bin"; break 2; fi
      done; fi
    # meta refresh / location
    r=$(grep -aoE '(https?:)?//[^"'"'"' <>]*(dw|dwn)[^"'"'"' <>]*' "$d/r.bin" 2>/dev/null|head -2)
    [ -n "$r" ] && say "  refresh? $r"
  done
done
[ -z "$got" ] && { say "FAIL $P"; exit 1; }
say "GOTfile size=$(stat -c%s "$got")"; cp "$got" "./res_${P}.apk"; ls -la "res_${P}.apk"
mkdir -p "$d/x"; ( cd "$d/x" && unzip -oq "$got" 2>>"$OUT" )
say "unzipped $(find "$d/x" -type f|wc -l) files"

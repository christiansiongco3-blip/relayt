#!/bin/bash
set -u
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
OUT=out.log; : > "$OUT"
say(){ echo "$@" | tee -a "$OUT"; }
P="${1:-com.coupang.mobile}"
SLUG="${2:-coupang}"
d="/tmp/apk_$P"; mkdir -p "$d"
got=""
for base in "https://${SLUG}.en.uptodown.com/android" "https://${SLUG}.uptodown.com/android"; do
  say "PAGE $base"
  code=$(curl -sSL -m 45 -A "$UA" "$base" -o "$d/p.html" -w '%{http_code}' 2>>"$OUT")
  say " http=$code size=$(stat -c%s "$d/p.html" 2>/dev/null)"
  cp "$d/p.html" "./res_${P}_p.html" 2>/dev/null
  say " DL-PAGE $base/download"
  code=$(curl -sSL -m 60 -A "$UA" -H "Referer: $base" "$base/download" -o "$d/dl.html" -w '%{http_code}' 2>>"$OUT")
  say "  dl http=$code size=$(stat -c%s "$d/dl.html" 2>/dev/null)"
  cp "$d/dl.html" "./res_${P}_dl.html" 2>/dev/null
  grep -oE '(https://[a-z0-9.]*uptodown\.com/(dwn|download)/[^"'"'"' <>]+|data-url="[^"]+")' "$d/dl.html" 2>/dev/null | sort -u | head -8 | tee -a "$OUT"
  for nx in $(grep -oE 'https://[a-z0-9.]*uptodown\.com/dwn/[^"'"'"' <>]+' "$d/dl.html" 2>/dev/null | sort -u | head -4); do
    say "  DLFILE $nx"
    code=$(curl -sSL -m 400 -A "$UA" -H "Referer: $base/download" "$nx" -o "$d/a.bin" -w '%{http_code}' 2>>"$OUT")
    say "   http=$code size=$(stat -c%s "$d/a.bin" 2>/dev/null)"
    if head -c 2 "$d/a.bin" 2>/dev/null | grep -q PK; then got="$d/a.bin"; break 2; fi
  done
  [ -n "$got" ] && break
  # log any download-ish hrefs
  say " DL-HREFS:"; grep -oE 'href="[^"]+"' "$d/p.html" 2>/dev/null | grep -iE 'download|version' | sort -u | head -15 | tee -a "$OUT"
  say " DOWNLOAD-TOKENS:"; grep -oE '/android/[^"'"'"' <>]*download[^"'"'"' <>]*' "$d/p.html" 2>/dev/null | sort -u | head -10 | tee -a "$OUT"
  cand=$(grep -oE 'https?://[^"'"'"' <>]*/android/download/[0-9]+' "$d/p.html" 2>/dev/null | sort -u | head -3)
  [ -z "$cand" ] && cand=$(grep -oE '/android/download/[0-9]+' "$d/p.html" 2>/dev/null | sed "s#^#https://${SLUG}.en.uptodown.com#" | sort -u | head -3)
  for dl in $cand; do
    say " DLPAGE $dl"
    curl -sSL -m 45 -A "$UA" -H "Referer: $base" "$dl" -o "$d/d.html" 2>>"$OUT"
    say "  d.html=$(stat -c%s "$d/d.html" 2>/dev/null)"
    cp "$d/d.html" "./res_${P}_d.html" 2>/dev/null
    for nx in $(grep -oE 'https://[a-z0-9.]*uptodown\.com/dwn/[^"'"'"' <>]+' "$d/d.html" 2>/dev/null | sed 's/\\//g;s/&amp;/\&/g' | sort -u | head -4) $(grep -oE 'https://dw\.uptodown\.com/[^"'"'"' <>]+' "$d/d.html" 2>/dev/null | sort -u | head -4); do
      say "  FILE $nx"
      code=$(curl -sSL -m 400 -A "$UA" -H "Referer: $dl" "$nx" -o "$d/a.bin" -w '%{http_code}' 2>>"$OUT")
      say "  http=$code size=$(stat -c%s "$d/a.bin" 2>/dev/null)"
      if head -c 2 "$d/a.bin" 2>/dev/null | grep -q PK; then got="$d/a.bin"; break 2; fi
    done
    [ -n "$got" ] && break
  done
  [ -n "$got" ] && break
done
[ -z "$got" ] && { say "FAIL uptodown $P"; exit 1; }
say "GOT size=$(stat -c%s "$got")"
mkdir -p "$d/x"; ( cd "$d/x" && unzip -oq "$got" 2>>"$OUT" )
say "unzipped $(find "$d/x" -type f | wc -l) files"

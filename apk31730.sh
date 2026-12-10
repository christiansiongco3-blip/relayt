#!/bin/bash
set -u
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
OUT=out.log; : > "$OUT"
say(){ echo "$@" | tee -a "$OUT"; }
P="${1:-com.coupang.mobile}"
SLUG="${2:-coupang}"
d="/tmp/apk_$P"; mkdir -p "$d"

# uptodown page (slug.en.uptodown.com/android) - try a few slug/region variants
got=""
for base in "https://${SLUG}.en.uptodown.com/android" "https://${SLUG}.uptodown.com/android" "https://couponapp.en.uptodown.com/android"; do
  say "PAGE $base"
  code=$(curl -sSL -m 45 -A "$UA" -o "$d/p.html" -w '%{http_code}' "$base" 2>>"$OUT")
  say " http=$code size=$(stat -c%s "$d/p.html" 2>/dev/null)"
  # find download page links
  for dl in $(grep -oE "${base%/android}/android/download/[0-9]+" "$d/p.html" 2>/dev/null | sort -u | head -3); do
    say " DLPAGE $dl"
    curl -sSL -m 45 -A "$UA" -H "Referer: $base" -o "$d/d.html" "$dl" 2>>"$OUT"
    say "  d.html=$(stat -c%s "$d/d.html" 2>/dev/null)"
    for nx in $(grep -oE 'https://dw\.uptodown\.com/[^"'"'"' <>]+' "$d/d.html" 2>/dev/null | sed 's/&amp;/\&/g' | sort -u | head -3); do
      say "  FILE $nx"
      code=$(curl -sSL -m 400 -A "$UA" -H "Referer: $dl" -o "$d/a.bin" -w '%{http_code}' "$nx" 2>>"$OUT")
      say "  http=$code size=$(stat -c%s "$d/a.bin" 2>/dev/null)"
      if head -c 2 "$d/a.bin" 2>/dev/null | grep -q PK; then got="$d/a.bin"; break 2; fi
    done
    # also data-url attr
    for nx in $(grep -oE 'data-url="[^"]+"' "$d/d.html" 2>/dev/null | sed 's/data-url="//;s/"$//;s/&amp;/\&/g' | head -2); do
      say "  DATAURL $nx"
      code=$(curl -sSL -m 400 -A "$UA" -H "Referer: $dl" -o "$d/a.bin" -w '%{http_code}' "$nx" 2>>"$OUT")
      say "  http=$code size=$(stat -c%s "$d/a.bin" 2>/dev/null)"
      if head -c 2 "$d/a.bin" 2>/dev/null | grep -q PK; then got="$d/a.bin"; break 2; fi
    done
  done
  [ -n "$got" ] && break
done
[ -z "$got" ] && { say "FAIL uptodown $P"; exit 1; }
say "GOT size=$(stat -c%s "$got")"
mkdir -p "$d/x"; ( cd "$d/x" && unzip -oq "$got" 2>>"$OUT" )
say "unzipped $(find "$d/x" -type f | wc -l) files"
# persist debug pages
[ -f "$d/p.html" ] && cp "$d/p.html" "./res_${P}_p.html"
[ -f "$d/d.html" ] && cp "$d/d.html" "./res_${P}_d.html"
gzip -c "$d/p.html" > "res_${P}_p.html.gz" 2>/dev/null || true

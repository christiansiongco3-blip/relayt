#!/bin/bash
set -u
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
OUT=out.log; : > "$OUT"
say(){ echo "$@" | tee -a "$OUT"; }

fetch(){ # url dest
  local code
  code=$(curl -sSL -m 400 -A "$UA" -H 'Referer: https://apkpure.com/' -o "$2" -w '%{http_code}' "$1" 2>>"$OUT")
  say "  http=$code size=$(stat -c%s "$2" 2>/dev/null) $1"
  if head -c 2 "$2" 2>/dev/null | grep -q 'PK'; then return 0; fi
  return 1
}

pkg_get(){ # pkg slug1 slug2
  local pkg="$1" slug="$2" slug2="${3:-$2}"
  local d="/tmp/apk_${pkg}"; mkdir -p "$d"
  local got=""
  for u in \
    "https://d.apkpure.com/b/APK/${pkg}?version=latest" \
    "https://d.apkpure.com/b/XAPK/${pkg}?version=latest" ; do
    say "TRY $u"
    if fetch "$u" "$d/a.bin"; then got="$d/a.bin"; break; fi
  done
  if [ -z "$got" ]; then
    say "apkcombo scrape $pkg"
    curl -sSL -m 60 -A "$UA" "https://apkcombo.com/${slug}/${pkg}/" -o "$d/pc.html" 2>>"$OUT"
    say "  apkcombo page=$(stat -c%s "$d/pc.html" 2>/dev/null)"
    for l in $(grep -oE 'https://download\.apkcombo\.com/[^"'"'"' ]+' "$d/pc.html" 2>/dev/null | sed 's/&amp;/\&/g' | sort -u | head -6); do
      say "TRY $l"; if fetch "$l" "$d/a.bin"; then got="$d/a.bin"; break; fi
    done
  fi
  if [ -z "$got" ]; then
    say "apkfab $pkg"
    curl -sSL -m 60 -A "$UA" "https://apkfab.com/${slug}/${pkg}/download" -o "$d/pf.html" 2>>"$OUT"
    say "  apkfab page=$(stat -c%s "$d/pf.html" 2>/dev/null)"
    for l in $(grep -oE 'https://[^"'"'"' ]+\.(apk|xapk)[^"'"'"' ]*' "$d/pf.html" 2>/dev/null | sed 's/&amp;/\&/g' | sort -u | head -6); do
      say "TRY $l"; if fetch "$l" "$d/a.bin"; then got="$d/a.bin"; break; fi
    done
  fi
  if [ -z "$got" ]; then
    say "apkmirror $pkg"
    curl -sSL -m 60 -A "$UA" "https://www.apkmirror.com/apk/${slug}/" -o "$d/pm.html" 2>>"$OUT"
    say "  apkmirror page=$(stat -c%s "$d/pm.html" 2>/dev/null)"
  fi
  if [ -z "$got" ]; then say "FAIL fetch $pkg from all hosts"; return 1; fi
  mkdir -p "$d/x"; ( cd "$d/x" && unzip -oq "$d/a.bin" 2>>"$OUT" )
  find "$d/x" -name '*.apk' 2>/dev/null | while read -r ia; do mkdir -p "${ia}.d"; ( cd "${ia}.d" && unzip -oq "$ia" 2>>"$OUT" ); done
  return 0
}

grepdir(){
  local tag="$1" root="$2"
  local rr="/tmp/res_${tag}.txt"; : > "$rr"
  find "$root" -type f \( -name '*.dex' -o -name '*.so' -o -name '*.bin' \) 2>/dev/null | while read -r f; do strings -n 6 "$f" >> "$rr"; done
  find "$root" -type f \( -name '*.xml' -o -name '*.json' -o -name '*.properties' -o -name '*.txt' -o -name '*.js' -o -name '*.html' -o -name '*.yml' -o -name '*.cfg' \) 2>/dev/null | while read -r f; do echo "### $f" >> "$rr"; cat "$f" >> "$rr"; done
  say "== RESULT ${tag} lines=$(wc -l < "$rr") =="
  { say "---- paypal/client_secret ----"; grep -niaE 'paypal|client_?secret|PAYPAL_CLIENT|clientSecret' "$rr" | sort -u | head -80
    say "---- stripe/adyen ----"; grep -naiE 'sk_live_|pk_live_|adyen|X-API-Key|apiKey|api_key' "$rr" | sort -u | head -80
    say "---- keycloak/xauth/handyman ----"; grep -niaE 'xauth\.coupang|handyman|keycloak|realms/|/protocol/openid|client_?id|grant_type' "$rr" | sort -u | head -80
    say "---- app-id/cas/payout/bank/secret ----"; grep -naiE 'APP-[A-Z0-9]{15,}|payout|masspay|bank|secret|PWD=|SIGNATURE' "$rr" | sort -u | head -80
    say "---- hosts ----"; grep -hoE 'https?://[a-zA-Z0-9._-]+\.coupang[a-z.]*' "$rr" 2>/dev/null | sort | uniq -c | sort -rn | head -30
  } 2>/dev/null
  gzip -c "$rr" > "res_${tag}.txt.gz"; ls -la "res_${tag}.txt.gz"
}

say "=== START $(date -u) ==="
pkg_get com.coupang.mobile coupang
pkg_get com.coupang.delivery coupang-flex-delivery coupang-delivery

for d in /tmp/apk_com.coupang.mobile /tmp/apk_com.coupang.delivery; do
  [ -d "$d/x" ] || { say "no extract $d"; continue; }
  tag=$(basename "$d" | sed 's/apk_//')
  grepdir "$tag" "$d/x"
done
say "=== DONE $(date -u) ==="

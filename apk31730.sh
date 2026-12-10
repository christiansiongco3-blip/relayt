#!/bin/bash
set -u
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
OUT=out.log; : > "$OUT"
say(){ echo "$@" | tee -a "$OUT"; }

get_aptoide(){ # pkg outfile
  python3 - "$1" "$2" <<'PY' 2>>"$OUT"
import sys,json,urllib.request
pkg,out=sys.argv[1],sys.argv[2]
UA='Mozilla/5.0'
urls=[f'https://ws75.aptoide.com/api/7/app/get/package_name={pkg}',
      f'https://ws2.aptoide.com/api/7/app/get/package_name={pkg}']
path=''; found_pkg=None
for u in urls:
    try:
        j=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=30))
    except Exception as e:
        print('ERR',u,repr(e)[:100]); continue
    data=j.get('nodes',{}).get('data',j.get('data',j))
    def find(o,depth=0):
        if depth>7: return None
        if isinstance(o,dict):
            if o.get('package')==pkg:
                f=o.get('file')
                if isinstance(f,dict) and f.get('path'): return f['path']
            for v in o.values():
                r=find(v,depth+1)
                if r: return r
        elif isinstance(o,list):
            for v in o:
                r=find(v,depth+1)
                if r: return r
        return None
    path=find(data)
    if path: print('FOUND',u,path); break
    else: print('NOFILE',u,str(j)[:140])
if not path: print('NOPATH'); sys.exit(1)
with open(out,'wb') as fp:
    resp=urllib.request.urlopen(urllib.request.Request(path,headers={'User-Agent':UA}),timeout=400); n=0
    while True:
        b=resp.read(65536)
        if not b: break
        fp.write(b); n+=len(b)
print('DONE',out,n)
PY
}

hits(){ # tag  root
  local tag="$1" root="$2"
  local rr="/tmp/s_${tag}.txt"; : > "$rr"
  find "$root" -type f \( -name '*.dex' -o -name '*.so' -o -name '*.bin' -o -name '*.dat' \) 2>/dev/null | while read -r f; do strings -n 6 "$f" >> "$rr"; done
  find "$root" -type f \( -name '*.xml' -o -name '*.json' -o -name '*.properties' -o -name '*.txt' -o -name '*.js' -o -name '*.html' -o -name '*.yml' -o -name '*.cfg' -o -name '*.conf' \) 2>/dev/null | while read -r f; do echo "### $f" >> "$rr"; cat "$f" >> "$rr"; done
  say "== $tag strings lines=$(wc -l < "$rr")"
  {
   echo "#### PAYPAL"; grep -naiE 'paypal|client_?secret|PAYPAL_CLIENT|clientSecret|RM=\*|SIGNATURE|PWD=' "$rr" | sort -u | head -120
   echo "#### STRIPE_ADYEN"; grep -naiE 'sk_live_|pk_live_|rk_live_|adyen|X-API-Key|apiKey|api_key|client_key' "$rr" | sort -u | head -120
   echo "#### KEYCLOAK"; grep -naiE 'xauth\.coupang|handyman|parcel_app|keycloak|realms/trans|/protocol/openid|grant_type|client_?id' "$rr" | sort -u | head -120
   echo "#### APIKEY_APPID"; grep -naiE 'AIza[0-9A-Za-z_-]{30,}|APP-[A-Z0-9]{15,}|AKIA[0-9A-Z]{16}|sk_[0-9a-zA-Z]{20,}' "$rr" | sort -u | head -80
   echo "#### PAYOUT_BANK"; grep -naiE 'payout|masspay|bank|iban|swift|wallet|settle' "$rr" | sort -u | head -80
   echo "#### HOSTS"; grep -hoE 'https?://[a-zA-Z0-9._-]+\.coupang[A-Za-z.]*' "$rr" 2>/dev/null | sort | uniq -c | sort -rn | head -60
  } > "res_${tag}_hits.txt" 2>/dev/null
  wc -l "res_${tag}_hits.txt"
  gzip -c "$rr" > "res_${tag}_strings.txt.gz" 2>/dev/null || true
}

one(){ local P="$1" d="/tmp/apk_$1"; mkdir -p "$d"
  say "=== aptoide $P ==="
  if get_aptoide "$P" "$d/a.apk" && head -c 2 "$d/a.apk" 2>/dev/null|grep -q PK; then
    say "OK $P size=$(stat -c%s "$d/a.apk")"; cp "$d/a.apk" "./res_${P}.apk"
    mkdir -p "$d/x"; ( cd "$d/x" && unzip -oq "$d/a.apk" 2>>"$OUT" )
    say "unzipped $P $(find "$d/x" -type f|wc -l)"
    hits "$P" "$d/x"
    return 0
  fi
  say "FAIL $P"; return 1
}
one com.coupang.mobile
one com.coupang.delivery
cp out.log "res_both_out.log" 2>/dev/null || true

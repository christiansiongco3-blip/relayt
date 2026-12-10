#!/usr/bin/env bash
mkdir -p out5
exec > >(tee out5.log) 2>&1
echo "start $(date -u) ip=$(curl -sS -m 10 https://api.ipify.org)"
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
W="https://web.archive.org/web"
f(){ lbl=$1; url=$2
  fn="out5/$(echo "$lbl" | tr '/.:?=&' '_________')"
  code=$(curl -sS -m 40 -A "$UA" -L --max-redirs 3 -o "${fn}.body" -D "${fn}.hdr" -w '%{http_code} %{size_download} %{remote_ip}' "$url" || echo FAIL)
  echo "$lbl -> $code"
}
f wb_root "$W/20260613032431id_/https://pay.tw.coupang.com/"
f wb_cpr  "$W/20260613033149id_/https://pay.tw.coupang.com/_sec/cpr/params"
f wb_big  "$W/20260613033218id_/https://pay.tw.coupang.com/VHjfD-8XB/XKP0N-I8/w/NJSa2L7h/ZW1mXg0E/PgV1ZX/dCQXxO"
f wb_home "$W/20260619193202id_/https://pay.tw.coupang.com/resources/20260609132041/dist-v2/gpayment/pages/home/home.js"
PK="pay.coupang.com"
f pk_cpr "https://$PK/_sec/cpr/params"
f pk_cpr2 "https://$PK/resources/20261207125033/dist-v2/gpayment/_sec/cpr/params"
echo "--- summary ---"
for b in out5/*.body; do sz=$(wc -c <"$b"); hd=$(head -c 100 "$b" | tr '\n' ' '); echo "$b $sz :: $hd"; done
echo "=== cpr params ==="; cat out5/wb_cpr.body 2>/dev/null | head -c 2500; echo
echo "=== root html scripts/pageName ==="; grep -oE 'pageName[^,}]*|__gpmt_[a-zA-Z_]+ *= *"[^"]*"|/resources/[^"'"'"' ]*|/pages/[^"'"'"' ]*' out5/wb_root.body 2>/dev/null | head -40
echo "=== big js secret grep ==="
grep -oiE 'paypal[a-z_]*|client_?id|client_?secret|adyen|stripe|sk_live|paypay|linepay|jko|ctbc|worldpay|merchant[_A-Za-z]*|apiKey|api_key|/join/[a-zA-Z0-9/_-]*' out5/wb_big.body 2>/dev/null | sort | uniq -c | sort -rn | head -50
echo done $(date -u)

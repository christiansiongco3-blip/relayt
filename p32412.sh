#!/usr/bin/env bash
mkdir -p out6
exec > >(tee out6.log) 2>&1
echo "start $(date -u) ip=$(curl -sS -m 10 https://api.ipify.org)"
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
RT="pay-tw-coupang-com.translate.goog"
f(){ lbl=$1; url=$2; comp=$3
  fn="out6/$(echo "$lbl" | tr '/.:?=&' '_________')"
  if [ "$comp" = "c" ]; then CC="--compressed"; else CC=""; fi
  code=$(curl -sS -m 45 -A "$UA" -L --max-redirs 3 $CC -o "${fn}.body" -D "${fn}.hdr" -w '%{http_code} %{size_download} %{remote_ip}' "$url" || echo FAIL)
  echo "$lbl -> $code"
}
# app bundle (cpr target) from KR pay host (live)
f app_kr "https://pay.coupang.com/Ui9Bub/mG/eh/YUjR/8dOamcDRxF/VJ1zGLE5wEN3/LA1aAQ/Dj/o9UkRpSj57AQ?v=null" c
# app bundle on pay.tw via translate (live path)
f app_tw "$RT/VHjfD-8XB/XKP0N-I8/w/NJSa2L7h/ZW1mXg0E/PgV1ZX/dCQXxO?_x_tr_sl=auto&_x_tr_tl=en&_x_tr_hl=en" c
# wayback retry with compressed
f wb_big2 "https://web.archive.org/web/20260613033218id_/https://pay.tw.coupang.com/VHjfD-8XB/XKP0N-I8/w/NJSa2L7h/ZW1mXg0E/PgV1ZX/dCQXxO" c
f wb_root2 "https://web.archive.org/web/20260613032431id_/https://pay.tw.coupang.com/" c
f wb_home2 "https://web.archive.org/web/20260619193202id_/https://pay.tw.coupang.com/resources/20260609132041/dist-v2/gpayment/pages/home/home.js" c
echo "--- sizes ---"
for b in out6/*.body; do echo "$b $(wc -c <"$b")"; done
echo "=== wb_root2 html key ==="
grep -aoE 'pageName[^,}]*|__gpmt_[A-Za-z_]+ *= *"[^"]*"|/resources/[^"'"'"' ]*\.js[^"'"'"' ]*' out6/wb_root2.body 2>/dev/null | head -40
echo "=== wb_home2 head ==="; head -c 600 out6/wb_home2.body
echo; echo "=== app bundle grep (kr+tw) ==="
cat out6/app_kr.body out6/app_tw.body 2>/dev/null | grep -oiE 'paypal[a-z_]*|client_?id|client_?secret|adyen|stripe|sk_live|paypay|linepay|jko|ctbc|worldpay|merchant[_A-Za-z]*|apiKey|api_key|accessToken|/join/[a-zA-Z0-9/_-]*|https?://[a-zA-Z0-9.-]+coupang[A-Za-z0-9./?=_-]*' 2>/dev/null | sort | uniq -c | sort -rn | head -60
echo done $(date -u)

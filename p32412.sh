#!/usr/bin/env bash
mkdir -p out2
exec > >(tee out2.log) 2>&1
echo "start $(date -u) ip=$(curl -sS -m 10 https://api.ipify.org)"
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
P="pay.""tw.coupang.com"
RT="pay-tw-coupang-com.translate.goog"
f(){ lbl=$1; url=$2
  fn="out2/$(echo "$lbl" | tr '/.:?=&' '_________')"
  code=$(curl -sS -m 25 -A "$UA" -L --max-redirs 3 -o "${fn}.body" -D "${fn}.hdr" -w '%{http_code} %{size_download} %{remote_ip} %{url_effective}' "$url" || echo FAIL)
  echo "$lbl -> $code"
}
R=/resources/20261207125033/dist-v2
for js in "$R/gpayment/pages/home/home.js" "$R/gpayment/pages/home/home.js.map" "$R/lang/COUPANG/zh_TW.js"; do
  n=$(echo "$js"|tr '/' '_')
  f "pay_$n" "https://$P$js"
  f "tgp_$n" "https://$RT$js?_x_tr_sl=auto&_x_tr_tl=en&_x_tr_hl=en"
  f "acdn_$n" "https://assets.coupangcdn.com$js"
  f "fcdn_$n" "https://front.coupangcdn.com$js"
  f "paykr_$n" "https://pay.coupang.com$js"
done
for u in \
 "https://$RT/join/loyalty/loyalty-registration?_x_tr_sl=zh-TW&_x_tr_tl=en&_x_tr_hl=en" \
 "https://$RT/join/loyalty/loyalty-registration?_x_tr_sl=auto&_x_tr_tl=en" \
 "https://$RT/join/?_x_tr_sl=auto&_x_tr_tl=en" \
 "https://pay.coupang.com/join/loyalty/loyalty-registration" \
 "https://pay.coupang.com/" ; do
  lbl=$(echo "$u"|md5sum|cut -c1-8)
  f "j_$lbl" "$u"
done
for g in "gpayment/pages/join/join.js" "gpayment/pages/join/loyalty/loyalty-registration.js" "gpayment/pages/loyalty/loyalty-registration.js" "gpayment/pages/join/loyalty-registration.js" "gpayment/pages/home/join.js"; do
  for o in "https://assets.coupangcdn.com$R/$g" "https://front.coupangcdn.com$R/$g" "https://$RT$R/$g?_x_tr_sl=auto&_x_tr_tl=en"; do
    f "g_$(echo "$o"|md5sum|cut -c1-8)" "$o"
  done
done
echo "--- bodies summary ---"
for b in out2/*.body; do sz=$(wc -c <"$b"); hd=$(head -c 80 "$b" | tr '\n' ' '); echo "$b $sz :: $hd"; done
echo "--- secret grep ---"
grep -rniE 'client_secret|clientsecret|paypal|adyen|stripe|sk_live|pk_live|merchantId|merchant_id|paypay|linepay|jko|ctbc|worldpay|apikey|api_key|accessToken|secretKey' out2/ --include='*.js' --include='*.body' 2>/dev/null | grep -v 'out2.log' | head -200 > out2/grep.txt
wc -l out2/grep.txt
echo done $(date -u)

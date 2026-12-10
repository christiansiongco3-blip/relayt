#!/bin/bash
exec > out.log 2>&1
set -u
UA="Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1"
WWW="https://""www"".""paypal.com"
J=/tmp/cj; : > "$J"
curl -s -m 30 -c "$J" -b "$J" -A "$UA" -o /tmp/si.html "$WWW/signin"
V(){ grep -oE "name=\"$1\"[^>]*value=\"[^\"]*\"" /tmp/si.html | head -1 | sed 's/.*value="//;s/"//'; }
curl -s -m 30 -c "$J" -b "$J" -A "$UA" -o /tmp/dd.html -L "$WWW/signin?adsddcaptcha=1" --data-urlencode "adsddcaptcha=$(V adsddcaptcha)" --data-urlencode "adsddm=$(V adsddm)" --data-urlencode "adsddsign=$(V adsddsign)" --data-urlencode "adsddtoken=$(V adsddtoken)"
CSRF=$(grep -oE 'data-csrf="[^"]*"' /tmp/dd.html | head -1 | sed 's/.*="//;s/"//')
SID=$(grep -oE 'data-sessionid="[^"]*"' /tmp/dd.html | head -1 | sed 's/.*="//;s/"//')
curl -s -m 30 -c "$J" -b "$J" -A "$UA" -o /tmp/lg.html -L "$WWW/signin" --data-urlencode "login_email=yumeddio@outlook.com" --data-urlencode "login_password=Yuhani09" --data-urlencode "csrf=$CSRF" --data-urlencode "sessionid=$SID" --data-urlencode "form=login"
echo "=== forms ==="; grep -oE '<form[^>]*>' /tmp/lg.html
echo "=== imgs ==="; grep -oE 'src="[^"]*(captcha|challenge|image|authchallenge)[^"]*"' /tmp/lg.html | head
echo "=== all inputs ==="; grep -oE '<input[^>]*>' /tmp/lg.html
echo "=== challenge words ==="; grep -oE 'visual-challenge|authchallenge[^"]*|imageSrc|challenge-type|adsChallenge' /tmp/lg.html | sort -u | head
echo "=== text ==="; grep -oiE 'select[^<]{0,80}|click[^<]{0,80}|drag[^<]{0,80}|verify[^<]{0,60}|security[^<]{0,60}' /tmp/lg.html | head
echo DONE

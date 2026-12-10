#!/bin/bash
exec > out.log 2>&1
set -u
UA="Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1"
WWW="https://""www"".""paypal.com"
J=/tmp/cj; : > "$J"
S=$(curl -s -m 30 -c "$J" -b "$J" -A "$UA" -o /tmp/si.html -w '%{http_code}' "$WWW/signin")
echo "GET1=$S size=$(wc -c </tmp/si.html)"
echo "--adsdd inputs--"; grep -oE '<input[^>]*name="adsdd[^>]*>' /tmp/si.html
echo "--form--"; grep -oE '<form[^>]*>' /tmp/si.html
echo "--datadome cookies--"; awk '!/^#/ && $6 ~ /datadome/{print $6"="$7}' "$J"
V(){ grep -oE "name=\"$1\"[^>]*value=\"[^\"]*\"" /tmp/si.html | head -1 | sed 's/.*value="//;s/"//'; }
C=$(V adsddcaptcha); M=$(V adsddm); G=$(V adsddsign); T=$(V adsddtoken)
echo "C=$C M=$M G=$G T=$T"
R=$(curl -s -m 30 -c "$J" -b "$J" -A "$UA" -o /tmp/dd.html -w '%{http_code} %{url_effective}' -L \
  "$WWW/signin?adsddcaptcha=1" --data-urlencode "adsddcaptcha=$C" --data-urlencode "adsddm=$M" --data-urlencode "adsddsign=$G" --data-urlencode "adsddtoken=$T")
echo "POST-dd :: $R size=$(wc -c </tmp/dd.html)"
echo "--after datadome cookies--"; awk '!/^#/ && $6 ~ /datadome/{print $6"="$7}' "$J"
grep -oE 'data-csrf="[^"]*"|data-sessionid="[^"]*"|login_email|hcaptcha|ads-dd' /tmp/dd.html | sort -u | head
echo DONE

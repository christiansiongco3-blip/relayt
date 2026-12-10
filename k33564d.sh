#!/bin/bash
exec > out.log 2>&1
set -x
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
for pkg in com.coupang.flex.mobile com.coupang.flex com.coupang.delivery com.coupang.deliverydriver; do
 echo "### $pkg"
 for u in "https://play.google.com/store/apps/details?id=$pkg" "https://apkcombo.com/x/$pkg" "https://apk.support/app/$pkg" "https://apkfab.com/x/$pkg"; do
   code=$(curl -sSL -m 25 -A "$UA" -o /tmp/p.html -w '%{http_code}' "$u" 2>/dev/null); sz=$(stat -c%s /tmp/p.html 2>/dev/null)
   echo "  $code $sz $u"
 done
 done
# apkpure variants
for pkg in com.coupang.flex.mobile com.coupang.flex; do
 for u in "https://d.apkpure.com/b/APK/$pkg?version=latest" "https://d.cdnpure.com/b/APK/$pkg?version=latest" "https://apkpure.com/x/$pkg/download"; do
  code=$(curl -sSL -m 30 -A "$UA" -H 'Accept: */*' -o /tmp/q.bin -w '%{http_code} %{size_download} %{content_type}' "$u" 2>/dev/null)
  echo "APKP $code $u"; head -c 200 /tmp/q.bin | strings | head -3
 done
done
echo DONE

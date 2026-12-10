#!/bin/bash
out=out.log
{
echo "=== root ==="; curl -s -m 20 -o /tmp/root -w "code=%{http_code} size=%{size_download}\n" https://sourcegraph.com/; head -c 200 /tmp/root; echo
for U in "https://sourcegraph.com/.api/search/stream?q=PAYPAL_CLIENT_SECRET+count:5&v=V3&t=standard" "https://sourcegraph.com/search/stream?q=PAYPAL_CLIENT_SECRET+count:5&v=V3&t=standard" "https://sourcegraph.com/.api/search/stream" "https://sourcegraph.com/.api/graphql"; do
  echo "=== $U ==="
  curl -s -m 25 -o /tmp/b -w "GET code=%{http_code} size=%{size_download}\n" -H "Accept: text/event-stream" "$U"; head -c 300 /tmp/b; echo
  curl -s -m 25 -o /tmp/b -w "POST code=%{http_code} size=%{size_download}\n" -H "Accept: text/event-stream" -H "Content-Type: application/x-www-form-urlencoded" --data "q=PAYPAL_CLIENT_SECRET count:5&v=V3&t=standard" "$U"; head -c 300 /tmp/b; echo
done
echo "=== dns ==="; getent hosts sourcegraph.com
echo "=== ip test with Host header ==="
IP=$(getent hosts sourcegraph.com | awk '{print $1}' | head -1); echo ip=$IP
curl -s -m 20 -o /tmp/b -w "code=%{http_code}\n" -H "Host: sourcegraph.com" "http://$IP/.api/search/stream?q=x&v=V3"; head -c 200 /tmp/b
} > $out 2>&1

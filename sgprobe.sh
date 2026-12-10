#!/bin/bash
out=out.log
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
{
for Q in 'paypal count:3' 'paypal_client_secret count:3'; do
 QE=$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$Q")
 echo "########## $Q"
 curl -s -m 70 --compressed -A "$UA" -H 'Accept: text/event-stream' -H 'Accept-Language: en-US,en;q=0.9' \
  "https://sourcegraph.com/.api/search/stream?q=$QE&v=V3&t=standard" -o sse.txt -w "code=%{http_code} size=%{size_download}\n"
 head -c 4000 sse.txt
 echo; echo "-----"
done
} > $out 2>&1

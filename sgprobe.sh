#!/bin/bash
out=out.log
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
t(){
  desc="$1"; shift
  code=$(curl -s -m 25 -o /tmp/b -w "%{http_code}" "$@")
  echo "[$desc] code=$code :: $(head -c 120 /tmp/b | tr '\n' ' ')"
}
{
curl -s -m 20 -c /tmp/cj -o /dev/null https://sourcegraph.com/
t "plain q=paypal" "https://sourcegraph.com/.api/search/stream?q=paypal"
t "q=test" "https://sourcegraph.com/.api/search/stream?q=test"
t "q=paypal+v3" "https://sourcegraph.com/.api/search/stream?q=paypal&v=V3"
t "q=paypal chromeUA" -A "$UA" "https://sourcegraph.com/.api/search/stream?q=paypal"
t "q=paypal cookie" -A "$UA" -b /tmp/cj "https://sourcegraph.com/.api/search/stream?q=paypal&v=V3&t=standard"
t "q=paypal acceptjson" -H "Accept: application/json" "https://sourcegraph.com/.api/search/stream?q=paypal"
t "q=paypal UA+ref" -A "$UA" -H "Referer: https://sourcegraph.com/search" -H "Accept: text/event-stream" "https://sourcegraph.com/.api/search/stream?q=paypal&v=V3&t=standard&sm=0&display=10"
t "q=count5" "https://sourcegraph.com/.api/search/stream?q=paypal%20count:5"
t "search page" -A "$UA" "https://sourcegraph.com/search?q=paypal&patternType=standard"
t "api search POST json" -A "$UA" -H "Content-Type: application/json" --data '{"query":"paypal"}' "https://sourcegraph.com/.api/search/stream"
t "api search GET noq" "https://sourcegraph.com/.api/search/stream"
t "graphql POST" -A "$UA" -H "Content-Type: application/json" --data '{"query":"{__typename}"}' "https://sourcegraph.com/.api/graphql"
t "orion" -A "$UA" "https://sourcegraph.com/.api/search/orion?q=paypal"
} > $out 2>&1

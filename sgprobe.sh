#!/bin/bash
out=out.log
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
{
for Q in 'PAYPAL_CLIENT_SECRET count:20' 'clientSecret paypal payout count:20'; do
 QE=$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$Q")
 echo "########## QUERY: $Q"
 curl -s -m 60 --compressed -A "$UA" -H 'Accept: text/event-stream' \
  "https://sourcegraph.com/.api/search/stream?q=$QE&v=V3&t=standard" -o sse.txt -w "code=%{http_code} size=%{size_download}\n"
 head -c 3000 sse.txt
 echo; echo "=== structure ==="
 python3 - <<'PY'
import json
raw=open('sse.txt').read()
for line in raw.split("\n"):
    if line.startswith("event: "): print("EVENT",line[7:])
    elif line.startswith("data: "):
        s=line[6:]
        try: j=json.loads(s)
        except Exception: print("  nonjson",s[:100]); continue
        if isinstance(j,list):
            for it in j[:2]:
                if isinstance(it,dict): print("  itemkeys",list(it.keys()))
        else: print("  objkeys",list(j.keys()))
PY
done
} > $out 2>&1

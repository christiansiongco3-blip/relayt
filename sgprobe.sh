#!/bin/bash
out=out.log
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
{
for Q in 'paypal count:10' 'PAYPAL_CLIENT_SECRET count:10' 'client_secret paypal count:10' 'PAYPAL_CLIENT_SECRET repo:gitlab count:10' 'PAYPAL_CLIENT_SECRET count:10 fork:yes archived:yes'; do
 QE=$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$Q")
 echo "########## $Q"
 curl -s -m 70 --compressed -A "$UA" -H 'Accept: text/event-stream' \
  "https://sourcegraph.com/.api/search/stream?q=$QE&v=V3&t=standard" -o sse.txt -w "code=%{http_code} size=%{size_download}\n"
 python3 - <<'PY'
import json
raw=open('sse.txt').read(); ev=None; nm=0; done=None; first=[]
for line in raw.split("\n"):
    if line.startswith("event: "): ev=line[7:].strip(); continue
    if not line.startswith("data: "): continue
    s=line[6:]
    if ev=="matches":
        try: arr=json.loads(s)
        except: continue
        if isinstance(arr,list):
            for it in arr:
                if isinstance(it,dict):
                    nm+=1
                    if len(first)<3: first.append((it.get("repository"),it.get("path")))
    if ev=="progress":
        try: j=json.loads(s)
        except: continue
        if j.get("done"): done=j.get("matchCount")
print("matches_events_items",nm,"done_matchCount",done)
for f in first: print("  ",f)
PY
done
} > $out 2>&1

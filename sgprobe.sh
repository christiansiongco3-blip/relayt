#!/bin/bash
out=out.log
UA='Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36'
{
for Q in 'repo:gitlab.com paypal count:5' 'repo:bitbucket.org paypal count:5' 'PAYPAL_CLIENT_SECRET repo:gitlab count:5' 'client_secret repo:gitlab paypal count:5' 'type:file PAYPAL_CLIENT_SECRET count:5' 'file:\.env paypal count:5'; do
 QE=$(python3 -c "import urllib.parse,sys;print(urllib.parse.quote(sys.argv[1]))" "$Q")
 echo "########## $Q"
 for a in 1 2 3; do
  code=$(curl -s -m 70 --compressed -A "$UA" -H 'Accept: text/event-stream' -H 'Accept-Language: en-US,en;q=0.9' \
   "https://sourcegraph.com/.api/search/stream?q=$QE&v=V3&t=standard" -o sse.txt -w "%{http_code}")
  echo " try$a code=$code"
  [ "$code" = "200" ] && break; sleep 7
 done
 python3 - <<'PY'
import json
raw=open('sse.txt').read(); ev=None; items=[]; done=None
for line in raw.split("\n"):
    if line.startswith("event: "): ev=line[7:].strip(); continue
    if not line.startswith("data: "): continue
    s=line[6:]
    if ev=="matches":
        try: j=json.loads(s)
        except: continue
        for it in (j if isinstance(j,list) else [j]):
            if isinstance(it,dict): items.append((it.get("repository"),it.get("path")))
    if ev=="progress":
        try: j=json.loads(s)
        except: continue
        if j.get("done"): done=j.get("matchCount")
print("doneCount",done,"items",len(items))
for i in items[:5]: print("  ",i)
PY
done
} > $out 2>&1

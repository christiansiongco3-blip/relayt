#!/bin/bash
set -u
UA='Mozilla/5.0'
OUT=out.log; : > "$OUT"
say(){ echo "$@"|tee -a "$OUT"; }
say "=== aptoide search coupang ==="
python3 - <<'PY' 2>>"$OUT" > res_flex_search.txt
import json,urllib.request
UA='Mozilla/5.0'
def walk(o):
  if isinstance(o,dict):
    if o.get('package') and o.get('name'): yield o['name'],o['package']
    for v in o.values(): yield from walk(v)
  elif isinstance(o,list):
    for v in o: yield from walk(v)
for host in ['ws75','ws2','ws74','ws58','ws57']:
  u=f'https://{host}.aptoide.com/api/7/apps/search/query=coupang/limit=50'
  try:
    j=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA}),timeout=25))
  except Exception as e:
    print('ERR',host,repr(e)[:80]); continue
  for n,p in dict.fromkeys(walk(j)):
    print(host,p,'|',n)
PY
say "lines=$(wc -l < res_flex_search.txt)"
sort -u res_flex_search.txt | grep -iE 'flex|delivery|handyman|tms' | head -30
echo "=== distinct packages ==="
cut -d' ' -f2 res_flex_search.txt | sort -u | head -40
cp out.log res_flex_search_out.log 2>/dev/null||true

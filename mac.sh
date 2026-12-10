#!/bin/bash
exec > out.log 2>&1
python3 - <<PY
import urllib.request,re
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15"
r=urllib.request.Request("https://www.paypal.com/signin?country.x=US&locale.x=en_US",headers={"User-Agent":UA})
try:
    b=urllib.request.urlopen(r,timeout=40).read()
    print("MACGET",len(b),b"login_email" in b, flush=True)
except Exception as e: print("MACERR",repr(e)[:100],flush=True)
PY


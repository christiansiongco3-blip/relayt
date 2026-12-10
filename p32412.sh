#!/usr/bin/env bash
mkdir -p out4
exec > >(tee out4.log) 2>&1
echo "start $(date -u) ip=$(curl -sS -m 10 https://api.ipify.org)"
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
T="https://pay.""tw.coupang.com/join/loyalty/loyalty-registration"
f(){ lbl=$1; url=$2
  fn="out4/$(echo "$lbl" | tr '/.:?=&' '_________')"
  code=$(curl -sS -m 30 -A "$UA" -L --max-redirs 3 -o "${fn}.body" -D "${fn}.hdr" -w '%{http_code} %{size_download} %{remote_ip}' "$url" || echo FAIL)
  echo "$lbl -> $code"
}
# alternate CORS/read proxies
f allorig "https://api.allorigins.win/raw?url=$(python3 -c "import urllib.parse;print(urllib.parse.quote('$T',safe=''))")"
f codetabs "https://api.codetabs.com/v1/proxy?quest=$(python3 -c "import urllib.parse;print(urllib.parse.quote('$T',safe=''))")"
f corsproxy "https://corsproxy.io/?url=$(python3 -c "import urllib.parse;print(urllib.parse.quote('$T',safe=''))")"
f things "https://thingproxy.freeboard.io/fetch/$T"
f jina "https://r.jina.ai/$T"
# wayback cdx + snapshot
f cdx "http://web.archive.org/cdx/search/cdx?url=pay.tw.coupang.com/*&output=json&limit=300&filter=statuscode:200&collapse=urlkey"
f cdx2 "http://web.archive.org/cdx/search/cdx?url=pay.tw.coupang.com/join*&output=json&limit=200"
# inspect pay.coupang.com root html
f pkroot "https://pay.coupang.com/"
echo "--- summary ---"
for b in out4/*.body; do sz=$(wc -c <"$b"); hd=$(head -c 90 "$b" | tr '\n' ' '); echo "$b $sz :: $hd"; done
echo "--- script srcs ---"
grep -rhoE '<script[^>]*src="[^"]*"' out4/*.body 2>/dev/null | sort -u | head -40
echo "--- cdx join urls ---"
grep -oE 'pay\.tw\.coupang\.com[^"]*' out4/cdx.body out4/cdx2.body 2>/dev/null | sort -u | head -60
echo done $(date -u)

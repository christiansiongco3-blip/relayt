#!/bin/bash
set -u
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
OUT=out.log; : > "$OUT"
say(){ echo "$@" | tee -a "$OUT"; }
P="${1:-com.coupang.mobile}"
d="/tmp/apk_$P"; mkdir -p "$d"
get_aptoide(){ # pkg outfile
  python3 - "$1" "$2" <<'PY' 2>>"$OUT"
import sys,json,urllib.request
pkg,out=sys.argv[1],sys.argv[2]
UA='Mozilla/5.0'
urls=[f'https://ws75.aptoide.com/api/7/app/get/package_name={pkg}',
      f'https://ws75.aptoide.com/api/7/apps/search/query={pkg}/limit=5',
      f'https://ws2.aptoide.com/api/7/app/get/package_name={pkg}']
path=''
for u in urls:
    try:
        r=urllib.request.Request(u,headers={'User-Agent':UA})
        j=json.load(urllib.request.urlopen(r,timeout=30))
    except Exception as e:
        print('ERR',u,e); continue
    # navigate
    data=j.get('nodes',{}).get('data',j.get('data',j))
    def find(o,depth=0):
        if depth>6: return None
        if isinstance(o,dict):
            f=o.get('file')
            if isinstance(f,dict) and f.get('path','').endswith('.apk'):
                return f['path']
            for v in o.values():
                r=find(v,depth+1)
                if r: return r
        elif isinstance(o,list):
            for v in o:
                r=find(v,depth+1)
                if r: return r
        return None
    path=find(data)
    if path: print('FOUND',path); break
    else: print('NOFILE',u, str(j)[:200])
if path:
    with open(out,'wb') as fp:
        resp=urllib.request.urlopen(urllib.request.Request(path,headers={'User-Agent':UA}),timeout=300)
        while True:
            b=resp.read(65536)
            if not b: break
            fp.write(b)
    print('DONE',out)
PY
  [ -s "$2" ] && return 0 || return 1
}
say "=== aptoide $P ==="
if get_aptoide "$P" "$d/a.apk"; then
  if head -c 2 "$d/a.apk"|grep -q PK; then
    say "OK aptoide size=$(stat -c%s "$d/a.apk")"; cp "$d/a.apk" "./res_${P}.apk"; ls -la "res_${P}.apk"
    mkdir -p "$d/x"; ( cd "$d/x" && unzip -oq "$d/a.apk" 2>>"$OUT" ); say "unzipped $(find "$d/x" -type f|wc -l)"
    cp out.log "./res_${P}_out.log" 2>/dev/null||true; exit 0
  fi
fi
say "FAIL $P"; cp out.log "./res_${P}_out.log" 2>/dev/null||true; exit 1

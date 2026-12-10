#!/bin/bash
set -u
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36'
OUT=out.log; : > "$OUT"
say(){ echo "$@" | tee -a "$OUT"; }

get_aptoide(){ # pkg outfile
  python3 - "$1" "$2" <<'PY' 2>>"$OUT"
import sys,json,urllib.request
pkg,out=sys.argv[1],sys.argv[2]
UA='Mozilla/5.0'
urls=[f'https://ws75.aptoide.com/api/7/app/get/package_name={pkg}',
      f'https://ws75.aptoide.com/api/7/apps/search/query=coupang/limit=20',
      f'https://ws2.aptoide.com/api/7/app/get/package_name={pkg}']
path=''
for u in urls:
    try:
        r=urllib.request.Request(u,headers={'User-Agent':UA})
        j=json.load(urllib.request.urlopen(r,timeout=30))
    except Exception as e:
        print('ERR',u,repr(e)[:120]); continue
    data=j.get('nodes',{}).get('data',j.get('data',j))
    def find(o,depth=0,wantpkg=None):
        if depth>7: return None
        if isinstance(o,dict):
            if wantpkg and o.get('package')==wantpkg:
                f=o.get('file')
                if isinstance(f,dict) and f.get('path'): return f['path']
            f=o.get('file')
            if (not wantpkg) and isinstance(f,dict) and f.get('path','').endswith(('.apk','.xapk')):
                return f['path']
            for v in o.values():
                r=find(v,depth+1,wantpkg)
                if r: return r
        elif isinstance(o,list):
            for v in o:
                r=find(v,depth+1,wantpkg)
                if r: return r
        return None
    path=find(data,0,pkg) or find(data,0,None)
    if path: print('FOUND',path); break
    else:
        try:
            diam=j.get('nodes',{}).get('meta',{}).get('data',{})
            print('NOFILE',u,'meta=',str(j)[:160])
        except: print('NOFILE',u,str(j)[:160])
if not path:
    print('NOPATH'); sys.exit(1)
with open(out,'wb') as fp:
    resp=urllib.request.urlopen(urllib.request.Request(path,headers={'User-Agent':UA}),timeout=400)
    n=0
    while True:
        b=resp.read(65536)
        if not b: break
        fp.write(b); n+=len(b)
print('DONE',out,n)
PY
}

one(){ # pkg
  local P="$1" d="/tmp/apk_$1"; mkdir -p "$d"
  say "=== aptoide $P ==="
  if get_aptoide "$P" "$d/a.apk" && head -c 2 "$d/a.apk" 2>/dev/null | grep -q PK; then
    say "OK $P size=$(stat -c%s "$d/a.apk")"
    cp "$d/a.apk" "./res_${P}.apk"
    mkdir -p "$d/x"; ( cd "$d/x" && unzip -oq "$d/a.apk" 2>>"$OUT" ); say "unzipped $P $(find "$d/x" -type f|wc -l)"
    find "$d/x" -name '*.apk' 2>/dev/null | while read -r ia; do mkdir -p "${ia}.d"; ( cd "${ia}.d" && unzip -oq "$ia" 2>>"$OUT" ); done
    return 0
  fi
  say "FAIL $P"; return 1
}
one com.coupang.mobile
one com.coupang.delivery
cp out.log "res_both_out.log" 2>/dev/null||true
# rev 1796900528

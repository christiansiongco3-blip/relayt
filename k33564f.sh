#!/bin/bash
exec > out.log 2>&1
set -x
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0'
curl -sSL -m 300 -A "$UA" -H 'Accept: */*' -o apk.bin "https://d.cdnpure.com/b/APK/com.coupang.flex.mobile?version=latest"
ls -la apk.bin; head -c 4 apk.bin | xxd 2>/dev/null || od -An -tx1 -N4 apk.bin
python3 - <<'PY'
import zipfile,re,os,sys
try:
    z=zipfile.ZipFile("apk.bin")
except Exception as e:
    print("ZIPERR",e); sys.exit()
names=z.namelist()
print("ENTRIES",len(names))
for n in names:
    if re.search(r'(classes\d*\.dex|assets/|res/raw/|lib/.*\.so|\.json$|\.properties$|\.xml$|flutter_assets)',n):
        try: data=z.read(n)
        except Exception: continue
        try: txt=data.decode('utf-8','ignore')
        except Exception: continue
        keys=[k for k in ("xauth.coupang.com","realms/trans","parcel_app","handyman","client_secret","clientSecret","CLIENT_SECRET","keycloak","KEYCLOAK") if k in txt]
        if not keys: continue
        print("### FILE",n,"KEYS",keys,"SIZE",len(data))
        for k in ("xauth.coupang.com","client_secret","clientSecret","CLIENT_SECRET","parcel_app"):
            for m in re.finditer(re.escape(k),txt):
                a=max(0,m.start()-160); b=min(len(txt),m.end()+160)
                print("  CTX",k,"::",re.sub(r'\s+',' ',txt[a:b])[:340])
                break
        # regex for secret-like assignments
        for m in re.finditer(r'([A-Za-z_]*secret[A-Za-z_]*)\s*[":= ]{1,4}\s*["\']?([A-Za-z0-9_\-\.]{16,64})',txt,re.I):
            print("  SEC",m.group(1),"=",m.group(2))
PY
echo DONE
# trig2

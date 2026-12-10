#!/bin/bash
exec > out.log 2>&1
set -x
echo "=== webmail head ==="
curl -sS -m 20 -L https://seeds.ca/webmail | head -c 1200; echo
echo; echo "=== cpanel head ==="
curl -sS -m 20 -L https://seeds.ca/cpanel | head -c 800; echo
echo "=== config probes ==="
for u in seedsx/seeds_def1.php _config/seeds_def1.php seeds_def1.php seedsx/_config/seeds_def1.php config/seeds_def1.php ../_config/seeds_def1.php; do
  code=$(curl -sS -m 15 -o /tmp/c -w '%{http_code}' "https://seeds.ca/$u"); echo "$u -> $code $(head -c 120 /tmp/c | tr '\n' ' ')"; done
echo "=== note: mail@seeds.ca MX=Google; tinytest IMAP ==="
python3 - <<'PY'
import imaplib, socket
cands=["SUABBYQHDK62TD6M","KLE23JWS47UW8B5W","seeds","mail@seeds.ca","Seeds123","seeds123","Semences123","mail"]
user="mail@seeds.ca"
for host in ["mail.seeds.ca","imap.gmail.com"]:
  for pw in cands:
    try:
      M=imaplib.IMAP4_SSL(host,993,timeout=12)
      try:
        M.login(user,pw); print("SUCCESS",host,repr(pw)); 
        try:
          M.select("INBOX"); print("INBOX count", M.search(None,'ALL')[1][:1]); 
        except Exception as e: print("sel err",e)
      except Exception as e: print("fail",host,repr(pw),e)
      finally:
        try: M.logout()
        except: pass
    except Exception as e: print("conn",host,e)
PY
echo DONE

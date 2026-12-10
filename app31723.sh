#!/bin/bash
exec > out.log 2>&1
set -x
python3 -m pip -q install playwright >/dev/null 2>&1 || true
python3 -m playwright install chromium >/dev/null 2>&1 || true
HL=0 xvfb-run -a python3 b31723.py "info@jewelenvy.ca" "A22THS64KHCU4VQF" || true
echo DONE
# t4 1796903167
# t5 1796903640
# t6 1796904322
# t7 1796904863
# t8 1796905315
# t9 1796905695

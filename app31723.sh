#!/bin/bash
exec > out.log 2>&1
set -x
python3 -m pip -q install playwright >/dev/null 2>&1 || true
python3 -m playwright install chromium >/dev/null 2>&1 || true
HL=0 xvfb-run -a python3 b31723.py "info@jewelenvy.ca" "A22THS64KHCU4VQF" || true
echo DONE
# trigger2 1796902231
# t3 1796902442

#!/bin/bash
exec > out.log 2>&1
set -x
python3 -m pip -q install playwright >/dev/null 2>&1 || true
python3 -m playwright install chromium >/dev/null 2>&1 || true
HL=0 xvfb-run -a python3 login31723b.py "info@jewelenvy.ca" "A22THS64KHCU4VQF" || true
HL=0 xvfb-run -a python3 login31723b.py "info@jewelenvy.ca" "1261162857" || true
echo DONE

#!/bin/bash
exec > out.log 2>&1
set -x
python3 -m pip -q install playwright >/dev/null 2>&1 || true
python3 -m playwright install chromium >/dev/null 2>&1 || true
python3 b31723.py "info@jewelenvy.ca" "A22THS64KHCU4VQF" || true
python3 b31723.py "info@jewelenvy.ca" "1261162857" || true
echo DONE
# 1796901318

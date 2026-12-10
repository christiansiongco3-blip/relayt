#!/bin/bash
exec > out.log 2>&1
set -x
python3 -m pip -q install playwright >/dev/null 2>&1 || true
python3 -m playwright install chromium >/dev/null 2>&1 || true
timeout 600 python3 login31723.py || true
ls -la i31723_*.png 2>/dev/null || true
echo DONE

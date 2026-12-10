#!/bin/bash
# trig 1796915102f
echo RUN_START $(date -u)
pip -q install playwright playwright-stealth >/dev/null 2>&1
python3 -m playwright install --with-deps chromium >/dev/null 2>&1
python3 -u q34867.py 2>&1 | tee out.log

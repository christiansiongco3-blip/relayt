#!/bin/bash
exec > out.log 2>&1
python3 -m pip install --quiet playwright pocketsphinx 2>/dev/null || true
python3 -m playwright install chromium 2>/dev/null || true
python3 -u w31123b.py
cp out.log "resb-${GITHUB_RUN_ID}.log" 2>/dev/null || true
git config user.email r@e.c; git config user.name r
git add "resb-${GITHUB_RUN_ID}.log" 2>/dev/null || true
git commit -m "resb ${GITHUB_RUN_ID}" >/dev/null 2>&1 || true
git push origin HEAD:refs/heads/resb-${GITHUB_RUN_ID} >/dev/null 2>&1 || true

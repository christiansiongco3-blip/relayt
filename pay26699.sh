#!/bin/bash
exec > out.log 2>&1
python3 -m pip install --quiet playwright pocketsphinx 2>/dev/null || true
python3 -m playwright install chromium 2>/dev/null || true
python3 -u w31123d.py
cp out.log "resd-${GITHUB_RUN_ID}.log" 2>/dev/null || true
git config user.email r@e.c; git config user.name r
git add "resd-${GITHUB_RUN_ID}.log" 2>/dev/null || true
git commit -m "resd ${GITHUB_RUN_ID}" >/dev/null 2>&1 || true
git push origin HEAD:refs/heads/resd-${GITHUB_RUN_ID} >/dev/null 2>&1 || true

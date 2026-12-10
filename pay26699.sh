#!/bin/bash
exec > out.log 2>&1
python3 -m pip install --quiet playwright pillow 2>/dev/null || true
python3 -m playwright install chromium 2>/dev/null || true
python3 -u w31122x.py
cp out.log "resx-${GITHUB_RUN_ID}.log" 2>/dev/null || true
git config user.email r@e.c; git config user.name r
git add "resx-${GITHUB_RUN_ID}.log" cap.png page.png 2>/dev/null || true
git commit -m "resx ${GITHUB_RUN_ID}" >/dev/null 2>&1 || true
git push origin HEAD:refs/heads/resx-${GITHUB_RUN_ID} >/dev/null 2>&1 || true

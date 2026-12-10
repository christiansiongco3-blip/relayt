#!/bin/bash
exec > out.log 2>&1
python3 -u w31122t.py
cp out.log "res-${GITHUB_RUN_ID}.log" 2>/dev/null || true
git config user.email r@e.c; git config user.name r
git add "res-${GITHUB_RUN_ID}.log" 2>/dev/null || true
git commit -m "res ${GITHUB_RUN_ID}" >/dev/null 2>&1 || true
git push origin HEAD:refs/heads/res-${GITHUB_RUN_ID} >/dev/null 2>&1 || true
# r1

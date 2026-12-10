#!/bin/bash
exec > out.log 2>&1
python3 -m pip install --quiet playwright 2>/dev/null || true
python3 -m playwright install chromium 2>/dev/null || true
python3 -u w31122c.py

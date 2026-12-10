#!/bin/bash
exec > out.log 2>&1
python3 -u w32926a.py || true
echo DONE $(date -u)

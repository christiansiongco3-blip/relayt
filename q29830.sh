#!/bin/bash
exec > out.log 2>&1
python3 qh.py || true
echo DONE
# t

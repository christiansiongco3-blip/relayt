#!/bin/bash
exec > out.log 2>&1
set -x
python3 qh.py || true
echo DONE

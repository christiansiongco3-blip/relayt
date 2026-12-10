#!/bin/bash
exec > out.log 2>&1
set -x
python3 b31723.py || true
echo DONE
# t10 1796906107
# t11 1796906230

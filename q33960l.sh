#!/bin/bash
mkdir -p i33960
rm -f out.log
python3 q33960l.py 2>&1 | tee out.log
# 133401

#!/bin/bash
SL="${B##*-}"
[ -z "$SL" ] && SL=1
rm -f out.log
python3 -u seeds2.py "$SL" 2>&1 | tee out.log

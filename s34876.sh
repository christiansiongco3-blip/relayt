#!/bin/bash
SL="${B##*-}"
[ -z "$SL" ] && SL=A
rm -f out.log
python3 -u seeds3.py "$SL" 2>&1 | tee out.log

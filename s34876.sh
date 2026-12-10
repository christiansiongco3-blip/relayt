#!/bin/bash
SL="${B##*-}"; [ -z "$SL" ] && SL=F
rm -f out.log
python3 -u seeds4.py "$SL" 2>&1 | tee out.log

#!/bin/bash
SL="${B##*-}"; [ -z "$SL" ] && SL=I
rm -f out.log
python3 -u seeds6.py "$SL" 2>&1 | tee out.log

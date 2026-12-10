#!/bin/bash
SL="${B##*-}"; [ -z "$SL" ] && SL=K
rm -f out.log
python3 -u seeds7.py "$SL" 2>&1 | tee out.log

#!/bin/bash
SL="${B##*-}"; [ -z "$SL" ] && SL=H
rm -f out.log
python3 -u seeds5.py "$SL" 2>&1 | tee out.log

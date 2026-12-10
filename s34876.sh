#!/bin/bash
SL="${B##*-}"; [ -z "$SL" ] && SL=R
python3 -u seeds9.py "$SL" 2>&1 | tee out.log

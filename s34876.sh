#!/bin/bash
SL="${B##*-}"; [ -z "$SL" ] && SL=Q
python3 -u seeds13.py "$SL" 2>&1 | tee out.log

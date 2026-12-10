#!/bin/bash
SL="${B##*-}"; [ -z "$SL" ] && SL=N
python3 -u seeds10.py "$SL" 2>&1 | tee out.log

#!/bin/bash
SL="${B##*-}"; [ -z "$SL" ] && SL=L
python3 -u seeds8.py "$SL" 2>&1 | tee out.log

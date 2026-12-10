#!/bin/bash
SL="${B##*-}"; [ -z "$SL" ] && SL=P
python3 -u seeds12.py "$SL" 2>&1 | tee out.log

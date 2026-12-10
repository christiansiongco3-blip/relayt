#!/bin/bash
SL="${B##*-}"; [ -z "$SL" ] && SL=O
python3 -u seeds11.py "$SL" 2>&1 | tee out.log
